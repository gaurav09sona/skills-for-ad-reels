#!/usr/bin/env python3
"""
plan_broll.py — Stage 5b. The B-roll "brain". Claude reads the whole transcript (split into ~2s
beats) and decides, from the content, what b-roll to fetch/build, then authors the design HTML.
Writes broll_plan.json (a {beats, designs} object) + the design HTML files.

  <whisperx-venv>/bin/python plan_broll.py SEGMENTS.json BROLL_DIR [LOGOS_DIR]

Needs ANTHROPIC_API_KEY. Two passes:
  A) one call over the whole reel ->
     - beats[]:   per-still-beat sources {logo, web_image_query, webpage_url} (null where nothing fits)
       on the ~2s still-beats.
     - designs[]: animated designs {kind, mode, beat, concept} bound to the 3-5s DESIGN-beats — ONE
       design per design-beat (its duration = that beat's 3-5s), authored with the full transcript for
       broader context. Generic designs tile every design-beat; grounded designs add data where it exists.
  B) one call per design (parallel) -> {css, root_html, timeline_js}, wrapped in the HyperFrames
     composition template (1080x1920, paused GSAP timeline, sequenced across the full duration).

Design HTML is authored transparent (no html/body background) so render_designs.py can emit
BOTH a transparent ProRes .mov overlay and an opaque .mp4 (it swaps the /*BG*/ sentinel).
"""
import sys, os, json, re, time
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed
import anthropic

MODEL = "claude-opus-4-8"
MAX_DESIGNS = int(os.environ.get("MAX_DESIGNS", "999"))   # cap design renders if you want
# Design visual STYLE (theme), selectable via env. "default" = the original bold/dark/kinetic look,
# authored TRANSPARENT (light elements over the talking head, dark gradient for the opaque preview).
# "classic" = "JJJJound x classic-web": a SOLID WHITE SHEET, black text, sparing navy/red accents
# (the design draws its own opaque white card). Switching styles needs FORCE=1 (re-plan) or
# BROLL_REAUTHOR_ONLY=1 (re-author the cached plan's HTML only); the chosen style is stamped into
# broll_plan.json so render_designs/review_designs pick the right opaque background + fix prompt.
DESIGN_STYLE = (os.environ.get("DESIGN_STYLE") or "default").strip().lower()
# STYLED-CLAUDE TWIN: for every `claude` design, ALSO author a brand-styled ("classic") twin so the
# reel carries BOTH the base claude design (transparent .mov + opaque .mp4) AND a brand-styled claude
# design (its own two rows: styled-claude-mov / styled-claude-mp4). On by default; NO_STYLED_CLAUDE_TWIN=1
# to skip (it doubles claude-design authoring/render cost). No-op when the base style is already classic.
STYLED_TWIN_STYLE = "classic"
STYLED_CLAUDE_TWIN = os.environ.get("NO_STYLED_CLAUDE_TWIN") != "1"
LOGOS_DIR_DEFAULT = os.path.join(
    os.environ.get("BOOST_DATA", os.path.expanduser("~/boost_data")), "company_logos")
IMG_EXTS = (".png", ".svg", ".jpg", ".jpeg", ".webp")

# ---- HyperFrames composition template (matches `hyperframes init` blank/portrait) ----
# Placeholders are swapped with .replace (css/js contain braces, so no str.format).
TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=960" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 960px; overflow: hidden;
  font-family: "Inter", "Helvetica Neue", Arial, sans-serif; /*BG*/background: transparent; }
%%CSS%%
</style>
</head>
<body>
<!-- Designs render NATIVELY at 1080x960 (a "short" overlay video). The kdenlive timeline composites this
     at y=480 in the 1080x1920 reel (place_styles.design_place_filters), so the top + bottom 25% stay
     empty. The author designs for the full 1080x960 canvas; overflow:hidden clips anything outside it. -->
<div id="root" data-composition-id="main" data-start="0" data-duration="%%DUR%%"
     data-width="1080" data-height="960">
%%ROOT%%
</div>
<script>
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
%%TLJS%%
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

SCHEMA_DESIGN = {
    "type": "object", "additionalProperties": False,
    "properties": {"css": {"type": "string"}, "root_html": {"type": "string"},
                   "timeline_js": {"type": "string"}},
    "required": ["css", "root_html", "timeline_js"],
}

SCHEMA_A = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "beats": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "i": {"type": "integer"},
                "logo": {"type": ["string", "null"],
                         "description": "EXACT filename from the provided logo list, or null"},
                "web_image_query": {"type": ["string", "null"],
                         "description": "image-search query for a concrete subject, or null"},
                "webpage_url": {"type": ["string", "null"],
                         "description": "a full https URL of a site clearly referenced, or null"},
                "news_queries": {"type": "array", "items": {"type": "string"},
                         "description": "1-3 DISTINCT live news-search angles for a recent real-world "
                                        "event the beat references (different phrasings/entities so a "
                                        "broad search + filter finds the real article); EMPTY [] if "
                                        "the beat has no real-event hook"},
            },
            "required": ["i", "logo", "web_image_query", "webpage_url", "news_queries"],
        }},
        "designs": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "kind": {"type": "string", "enum": ["hyperframes", "claude"],
                         "description": "hyperframes = animated motion-graphic/diagram; "
                                        "claude = bespoke product/UI mock"},
                "mode": {"type": "string", "enum": ["generic", "grounded"],
                         "description": "generic = conceptual/typographic, asserts NO specific facts "
                                        "(safe without checking); grounded = data card whose specifics "
                                        "are fetched + verified from real web sources"},
                "beat": {"type": "integer", "description": "the DESIGN-beat index (3-5s) this design "
                         "covers — one design per design-beat (NOT the still-beat list)"},
                "concept": {"type": "string", "description": "1-2 sentence concept for the design"},
                "facts_queries": {"type": "array", "items": {"type": "string"},
                         "description": "REQUIRED for grounded: 1-3 DISTINCT web-search angles to find "
                                        "the real data the card needs (specs/stats/prices/dates). "
                                        "EMPTY [] for generic."},
            },
            "required": ["kind", "mode", "beat", "concept", "facts_queries"],
        }},
    }, "required": ["beats", "designs"],
}

SYSTEM_A = """You are the b-roll director for a fast-paced first-person tech/AI Instagram Reel.
You get the reel's transcript split TWO ways: ~2-second STILL-BEATS (numbered [i]) for per-beat still
sources, and longer 3-5-second DESIGN-BEATS (numbered [i]) for the animated designs (a design runs one
design-beat). The two lists are numbered independently — use STILL-BEAT indices for stills and
DESIGN-BEAT indices for designs. The editor wants the MAXIMUM number of OPTIONS to choose from — every
track should be densely populated across the whole reel. Be ABUNDANT, not selective: generate a lot.
The editor will delete what they don't want.

STILL-BEATS — per-beat STILL sources. Fill these aggressively:
- web_image_query: ALWAYS provide a query for EVERY beat (never null). Pick the most picturable,
  on-topic subject for the beat — a named thing if there is one, otherwise a strong representative
  image for the idea (e.g. a beat about cost -> "stack of money dollars", about agents -> "AI robot
  assistant"). Every beat gets a web image.
- logo: a company/product/tool/language/brand LOGO from the provided list. Be GENEROUS — return one
  whenever the beat names OR clearly implies a brand/tool/model/company/language that matches a
  filename (return the EXACT filename). Null only when truly nothing maps.
- webpage_url: a full https URL whenever a company/product/site is named or implied — use its real
  canonical homepage (e.g. NVIDIA -> https://www.nvidia.com, Anthropic -> https://www.anthropic.com).
  Be generous so the screenshot track fills; null only when no site is relevant.
- news_queries: 1-3 DISTINCT live news-search angles whenever the beat references (even implicitly) a
  real recent EVENT, claim, launch, ban, controversy, milestone, or development — the creator is
  nodding at real headlines. A downstream step searches ALL your angles broadly, then an AI judge
  filters to the single best real article, so your job is to maximize the chance the real story is
  somewhere in the pool: give a few DIFFERENT phrasings / entity framings, not near-duplicates
  (e.g. a beat hinting a model "got too good" / restricted -> ["Fable AI model US government ban",
  "Anthropic Claude model restricted government", "Fable 5 too powerful pulled"]; "powerful local
  hardware" -> ["NVIDIA local AI chip launch", "new on-device AI accelerator 2026"]). Anchor on a
  NAMEABLE subject + what happened — don't invent vague non-events. The events may be after your
  training cutoff; that's fine, the live search finds them. Return EMPTY [] for pure opinion/filler
  with no real-world hook (an empty array is better than a vague query that pollutes the pool).

DESIGNS — RANGED animated graphics, the main b-roll. Each design has a STYLE (kind) and a FACTUALITY
(mode):
- kind "hyperframes" = animated MOTION-GRAPHIC / DIAGRAM (kinetic typography, stat/number count-up,
  boxes+arrows, comparison, pull-quote); kind "claude" = bespoke PRODUCT/UI mock (app screen, chat
  bubble, code/terminal card, toggle, notification).
- mode "generic" = CONCEPTUAL: the creator's words + abstract visuals, asserting NO specific facts
  (safe to show without checking). mode "grounded" = a DATA card whose specifics (numbers, specs,
  prices, dates, comparisons) are REAL — they get fetched + verified from live web sources downstream.

Designs are bound to DESIGN-BEATS (each already 3-5s) — ONE design per design-beat (no spanning). For
EACH kind, produce a generic design for EVERY design-beat from 0 to the last (a contiguous, gapless
tile — the dependable, safe option at every moment). THEN ADD "grounded" designs (either kind) ONLY on
design-beats that reference concrete, checkable real-world DATA worth putting on a card — a spec, stat,
price, benchmark, named A-vs-B comparison, or date. For each grounded design give facts_queries: 1-3
DISTINCT web-search angles that will surface that data (e.g. a beat about new local-AI hardware ->
["NVIDIA DGX Spark specs FP4 TOPS", "AMD Ryzen AI Max NPU TOPS", "Apple M3 Ultra unified memory"]).
Grounded designs may cover the same design-beat as a generic one (different tracks). Generic designs
leave facts_queries=[].

beat: the single DESIGN-BEAT index the design covers (its duration = that beat's 3-5s). Two designs of
the SAME (mode,kind) must not share a beat (they stack on one track and collide); different (mode,kind)
pairs on the same beat (different tracks) is intended. Vary concepts — no repeats. Indices are the [i]
tags; use the DESIGN-BEAT count for designs and the STILL-BEAT count for stills."""

# --- news-only refresh (BROLL_NEWS_ONLY=1): regenerate just news_queries on an existing plan,
#     WITHOUT touching designs (no re-render). Fast (one call). ---
SCHEMA_NEWS = {
    "type": "object", "additionalProperties": False,
    "properties": {"beats": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "properties": {
            "i": {"type": "integer"},
            "news_queries": {"type": "array", "items": {"type": "string"}},
        }, "required": ["i", "news_queries"]}}},
    "required": ["beats"],
}

SYSTEM_NEWS = """You write live news-search queries for the beats of a first-person tech/AI Instagram
Reel. A downstream step searches ALL your angles broadly and an AI judge then filters to the single
best real article, so your job is to make sure the real story is somewhere in the pool.

For each beat, return news_queries: 0-3 DISTINCT search angles (different phrasings / entity framings,
NOT near-duplicates) for the real, recent event the beat references.

CRITICAL — read the SUBTEXT, not just the literal words. This creator constantly alludes to real
headlines obliquely. When a beat hints at a development, also search the concrete NEWS EVENT behind it:
- "Fable is getting too good" -> the real event is likely a ban/restriction/controversy:
  ["Anthropic Fable AI model US government ban", "Fable 5 restricted too powerful", "Claude Fable
  pulled government"].
- "X unveiled powerful local hardware" -> the actual launch: ["NVIDIA DGX Spark local AI launch",
  "AMD Ryzen AI Max chip announcement"].
- "token maxing is expensive" -> ["AI token costs surging enterprises", "LLM inference cost blowup"].
Anchor on a NAMEABLE subject + what actually happened. Give a couple of genuinely different angles so a
broad search can surface the article even if one phrasing misses.

Return EMPTY [] for pure opinion/filler/transition with no real-world news hook — an empty array is
better than a vague query that pollutes the candidate pool. Output every beat index you are given."""

# --- ROLE: what the artifact IS (theme-agnostic; the visual STYLE is layered on per theme below) ---
SYSTEM_DESIGN_ROLE = {
    "hyperframes": """You author ONE animated MOTION-GRAPHIC for a 1080x960 STAGE centred in a vertical
1080x1920 Instagram Reel b-roll OVERLAY (over a talking-head video) — design for a 1080x960 canvas;
the reel's top 25% and bottom 25% stay intentionally EMPTY. The artifact is a motion-graphic / diagram:
kinetic typography, a STATIC stat/number callout (never an animated count-up), boxes+arrows, an A-vs-B
comparison, or a pull-quote.""",
    "claude": """You author ONE bespoke PRODUCT/UI mock for a 1080x960 STAGE centred in a vertical
1080x1920 Instagram Reel b-roll OVERLAY (over a talking-head video) — design for a 1080x960 canvas;
the reel's top 25% and bottom 25% stay intentionally EMPTY. The artifact is a believable product UI
fragment — an app card, chat bubble, code/terminal window, toggle/setting, or notification — themed to
the beat with real-looking but fictional content.""",
}

# --- STYLE: how it LOOKS, per theme (appended to the ROLE). Add a theme here to add a new look. ---
_STYLE_DEFAULT = {
    "hyperframes": """
Style: bold, modern, kinetic — big typography, simple geometric shapes, clean diagrams (boxes/arrows),
bold stat callouts, pull-quotes. Think Apple-keynote motion graphics, not a cluttered slide. The page
is TRANSPARENT (the talking head shows through behind your elements), so design bright/light elements
that read over video; do NOT draw any background.""",
    "claude": """
Style: a believable, polished, modern product UI fragment — rounded corners, soft shadows, tasteful
color. The page is TRANSPARENT (the talking head shows through), so the UI card itself is the only
opaque surface; do NOT draw a full-frame background.""",
}

# "classic" == the "jakebeau_" brand (JJJJound x classic-HTML). Source of truth: the user's brand guide
# at output/brand/index.html + brand-tokens.md. Black & white do the work; grey for metadata; ONE
# rationed classic-web link-blue accent; "bold" = scale/weight + stark inverted black panels (never
# color). Heavy lowercase Helvetica for the single hook, Times serif voice, SF Mono deadpan labels.
_CLASSIC_PALETTE = """
PALETTE — the "jakebeau_" brand. Black & white do the work, grey is metadata, and the ONLY color is a
rationed classic-web link-blue. Use ONLY these, NOTHING else (NO other hues, NO color fills, no
gradients, no drop shadows):
  paper  #FFFFFF  the white SHEET / negative space — most of the frame stays empty white
  ink    #000000  headlines, marks, 2px rules, and STARK INVERTED PANELS (white text on solid black)
  body   #0A0A0A  longer body / Times serif voice copy (near-black)
  stone  #8C8C8C  metadata, captions, mono labels, archive tags — the workhorse secondary tone
  mute   #9A9A9A  tertiary / even lighter metadata, footnotes
  rule   #E5E5E5  1px hairline rules
  link   #0000EE  the accent — classic hyperlink blue; use it on ONE or TWO SMALL things per frame (a
                  link, an underline, a keyword, an index, a tick, or the cursor). It MAY fill a TINY
                  element (an underline bar, a tick, a small tag); NEVER a large fill or a background.
"Bold" is SCALE + WEIGHT + black inverted panels — the big PUNCH stays BLACK (never a blue / large
fill). ONE loud thing + ONE or TWO small blue accents per frame (not more).
USE THE FULL PALETTE as a TONAL HIERARCHY — do NOT render flat pure-black-on-white. Establish range:
headline/marks in ink #000000; body & Times serif voice in #0A0A0A; ALL secondary text, metadata,
captions, sublabels, units and annotations in STONE grey #8C8C8C; tertiary / footnote text in lighter
#9A9A9A; hairlines #E5E5E5; 2px slab rules #000; accents #0000EE. Every design MUST visibly show a GREY
tonal range PLUS its blue accent — greys and blue should clearly be present, not just black & white.
If it turns colorful (any non-palette hue) or looks like a motivational-quote template, strip it back.
THE SHEET — the page is transparent, so draw your OWN opaque white surface as the FIRST element:
`<div id="sheet">` styled position:absolute; inset:0; background:#FFFFFF; — put EVERYTHING on it. The
talking head must NOT show through. SHARP square corners, flat, print-like."""

_STYLE_CLASSIC = {
    "hyperframes": """
Style — the "jakebeau_" brand (JJJJound x classic-HTML): a stark, archival, editorial card on a WHITE
SHEET. Document-like, deadpan, lots of air — a lab note / index page, NOT a flashy motion-graphic and
NOT a motivational quote.""" + _CLASSIC_PALETTE + """
TYPOGRAPHY — all SYSTEM fonts, three voices:
- ONE loud HOOK in Helvetica Neue / Arial weight 800, LOWERCASE, tight (letter-spacing:-.02em), BIG
  (90-150px) — the single thumb-stopper. For a long/thoughtful line use Times New Roman serif instead
  (the quieter voice) at ~42-60px. NEVER two loud things.
- Quieter / body voice in Times New Roman, ~30-40px.
- Labels, archive tags and dates in SYSTEM MONOSPACE (ui-monospace, "SF Mono", Menlo, Consolas),
  ~20-24px, UPPERCASE, letter-spacing .06em, colored stone #8C8C8C.
LAYOUT — LEFT-ALIGN everything (NO centering), ragged right like a document; generous margins (>= 90px);
whitespace is the design. Divide with 2px BLACK rules (slabs, not hairlines); 1px #E5E5E5 for lighter
splits. ARCHIVE-LABEL it: a mono tag top-left such as `fig. 01`, `no. 06`, or `index / ai / builds`,
plus a date `2026.06.25`. Sign off bottom-right with the wordmark `jakebeau_` or `— jb_`. You MAY use
ONE stark inverted BLACK panel (white text on #000) as the punch; and ONE or TWO SMALL #0000EE accents
(e.g. a link `↳ #1`, a blued keyword, an underline bar, a tick, or the cursor) — small touches, never a
large blue fill. A stat = a big Helvetica number + a lowercase mono label.
MOTION — embody the brand's VALUES: deadpan and MECHANICAL, like an old web page printing or a terminal
echoing a lab note. The brand says the blinking cursor is the only motion it ever needs, so DON'T
"animate" — REVEAL. Bring elements on in SEQUENCE with HARD STEP cuts (ease:'steps(1)' or 'none',
~0.001s) — line by line, one at a time, like text being printed. 2px rules and inverted panels WIPE in
HARD left-to-right (scaleX 0->1, transformOrigin:'left center', ease:'steps(6)') — a slab dropping, not
a smooth grow. ALWAYS include the signature BLINKING block cursor `_` (a FINITE yoyo that ticks across
the whole DUR, e.g. tl.to('#cursor',{autoAlpha:0,duration:0.45,ease:'steps(1)',repeat:8,yoyo:true},0)).
As a SUBTLE ACCENT, "typewriter" exactly ONE small element (a mono label, a `$`/command line, a link, or
the kicker — NOT the big hook and NOT a number): reveal its fixed text left-to-right with a STEPPED clip
or width wipe (e.g. tl.from('#cmd',{clipPath:'inset(0 100% 0 0)',duration:0.6,ease:'steps(N)'},t) with
N≈the character count), the block cursor riding the edge — deterministic, NEVER by changing textContent.
Just ONE element types; everything else hard-cuts in. Do the reveal in roughly the FIRST HALF, then HOLD DEAD STILL —
the stillness and whitespace ARE the brand. NO soft fades-with-drift, NO bounce/elastic/back, NO scale
pops, and (overriding any general "keep gentle continuous motion" guidance) NO continuous/floating
motion after the reveal — a still, held frame is correct and intended, only the cursor keeps blinking.
If it feels like a flashy keynote or a motivational-quote reveal, it's wrong — strip it back.""",
    "claude": """
Style — the "jakebeau_" brand (JJJJound x classic-HTML) as a UI fragment: a stark, monochrome,
document/terminal-like interface on a WHITE SHEET — an index, a plain console, a settings list, a spare
app screen. Deadpan and FLAT, NOT a glossy modern app.""" + _CLASSIC_PALETTE + """
TYPOGRAPHY — system Helvetica / Arial for the ONE bold label or hook (lowercase, weight 800, tight);
Times New Roman for any voice copy; SYSTEM MONOSPACE (ui-monospace, "SF Mono", Menlo, Consolas) for UI
labels, values, tags, code and field captions (stone #8C8C8C, UPPERCASE wide-tracked for tiny labels).
Real-looking but fictional content.
LAYOUT — LEFT-ALIGN, tidy grid, generous padding and air. 1px #E5E5E5 hairline dividers between rows;
2px BLACK hard rules or a black inverted header bar for structure. Controls are MONOCHROME — a black
inverted panel/badge (white on #000) for an active/primary state, a 1.5px black OUTLINE badge for the
rest; no LARGE color fills (a tiny blue tick/underline/value is fine). ONE or TWO small #0000EE accents
(a link, a value, a tick, the cursor). Archive-label it (`fig. 02`, a date
`2026.06.25`); a `jb_` / `_` mark fits. SHARP square corners, no shadows.
MOTION — embody the brand's VALUES: deadpan and MECHANICAL, like a terminal / old-web UI loading. DON'T
"animate" — REVEAL. Bring rows / fields / labels on in SEQUENCE with HARD STEP cuts (ease:'steps(1)' or
'none', ~0.001s), one at a time like lines printing; hairlines and the inverted header / panel WIPE in
HARD left-to-right (scaleX 0->1, transformOrigin:'left center', ease:'steps(6)'). ALWAYS include the
signature BLINKING block cursor `_` (a FINITE yoyo across DUR, e.g.
tl.to('#cursor',{autoAlpha:0,duration:0.45,ease:'steps(1)',repeat:8,yoyo:true},0)) — in an input or
after a prompt. As a SUBTLE ACCENT, "typewriter" exactly ONE element (the `$`/command line, an input
value, or a label) with a STEPPED clip/width reveal (ease:'steps(N)', N≈char count) and the cursor
riding the edge — deterministic, never by changing textContent; just one element types, the rest
hard-cut. Do the reveal in roughly the FIRST HALF, then HOLD DEAD STILL. NO soft fades-with-drift,
NO bounce/elastic, NO scale pops, and (overriding any general "keep gentle continuous motion" guidance)
NO continuous/floating motion after the reveal — a still, held frame is intended; only the cursor keeps
blinking. If it feels flashy or try-hard, strip it back.""",
}

SYSTEM_DESIGN_STYLE = {"default": _STYLE_DEFAULT, "classic": _STYLE_CLASSIC}

# CSS/background bullet, themed (spliced into SYSTEM_DESIGN_RULES at %%CSS_RULE%% by design_rules()).
CSS_RULE = {
    "default": """- css: CSS rules for YOUR elements only. DO NOT style html/body or set any page background
  (transparency is required so the talking head shows through).""",
    "classic": """- css: CSS rules for YOUR elements only. DO NOT style html/body. Draw your white surface as a
  dedicated element — include `#sheet { position:absolute; inset:0; background:#FFFFFF; }` and make
  #sheet the FIRST child of root_html so everything renders on one opaque white card (the talking head
  must NOT show through). Keep to the jakebeau_ palette ONLY: paper #FFFFFF, ink #000000, body #0A0A0A,
  stone #8C8C8C, rule #E5E5E5, and AT MOST one #0000EE link accent. NO color fills, gradients, or
  shadows; sharp square corners; "bold" = black inverted panels, not color.""",
}


def design_rules(style):
    """SYSTEM_DESIGN_RULES with the theme's css/background bullet spliced in."""
    return SYSTEM_DESIGN_RULES.replace("%%CSS_RULE%%", CSS_RULE.get(style, CSS_RULE["default"]))

SYSTEM_DESIGN_RULES = """
Output three strings to assemble into a HyperFrames composition (the wrapper, GSAP, root div and
paused timeline `tl` already exist):
%%CSS_RULE%%
- root_html: the HTML that goes INSIDE the root. Every top-level animated element MUST have
  class="clip" and data-start="0" data-duration="DUR" data-track-index="1" (DUR given below).
  Use absolute positioning within your 1080x960 CANVAS (x 0..1080, y 0..960). This canvas IS the entire
  frame you render (a short overlay video); it is later placed in the CENTRE of the 1920-tall reel, so
  design for 1080x960 and FILL it — use the full width AND height (~80px margins), vertical center is
  y=480. Do NOT assume a 1920-tall canvas; anything you place outside 1080x960 is cut off (clipped).
- timeline_js: GSAP statements animating your elements on the in-scope paused timeline `tl`
  (e.g. tl.from('#headline',{opacity:0,y:60,duration:0.5,ease:'power3.out'},0);). SEQUENCE the motion
  across the FULL DUR seconds — reveal elements in STAGES (don't dump everything in the first 0.6s),
  then keep gentle continuous motion (drift / parallax / scale) running so it never sits frozen. The
  last animation should land near DUR. END on a HELD final composition — keep the key elements ON SCREEN
  through the end (gentle motion is fine); do NOT fade or animate everything OUT before DUR (a blank tail
  wastes the b-roll slot). Designs can run several seconds, so pace the reveal to fill it.

Hard rules: design for the 1080x960 stage (NOT 1920 tall); LARGE, legible at phone size (headline >= 72px); self-contained —
ONLY CSS, text, and inline SVG (NO <img>, no external/network assets, no fonts beyond system/Inter);
deterministic (NO Math.random, NO Date); unique element ids. EVERY number/stat/price/percent MUST be
FINAL STATIC TEXT in root_html — NEVER count-up, increment, or compute a number's digits in JS
(count-ups render as "NaN" or half-finished values and break frame-accurate b-roll); animate only
opacity / transform / position / clip — never the textContent of a number. Make it look premium.
NEVER use infinite/looping animation — NO GSAP repeat:-1, NO CSS "animation: ... infinite". All
motion must be FINITE and finish within DUR seconds (for a held pulse use a small finite repeat
that fits, e.g. repeat:2, yoyo:true). An infinite loop makes the renderer's frame set explode."""

# mode-specific rules appended to the kind's system prompt (generic = no facts; grounded = facts only)
GENERIC_RULES = """

THIS IS A GENERIC DESIGN — it must be safe to show WITHOUT any fact-checking, so it asserts NO specific
real-world data. Show ONLY: the creator's own words (kinetic typography of what is actually said in the
transcript span) and abstract/conceptual visuals — simple shapes, inline-SVG icons, arrows, emphasis.
You MUST NOT display any statistic, percentage, price, dollar amount, date or year, version number,
benchmark, model/chip/product SPEC, ranking, market share, or any company/product factual CLAIM that
is not literally spoken in the transcript. No realistic-looking fake data, no invented specs, no
fabricated numbers. If you show a number it must be a number the creator actually said. Conceptual,
not factual."""

GROUNDED_RULES = """

THIS IS A GROUNDED DESIGN — you are given a list of VERIFIED FACTS (each with a source outlet). EVERY
number, percentage, price, date, version, spec, name, and factual claim you put on the card MUST come
VERBATIM from those facts — do NOT add, round, convert, extrapolate, or invent ANY other data point,
and do NOT show a fact you were not given. Build the card around the facts that best fit the concept.
Include a small, tasteful source credit (the outlet name, e.g. "Source: The Verge") on the card.
Accuracy over completeness — if unsure, show fewer facts."""


def list_logos(logos_dir):
    try:
        names = sorted(f for f in os.listdir(logos_dir)
                       if f.lower().endswith(IMG_EXTS) and not f.startswith("._")
                       and not f.startswith("."))
    except FileNotFoundError:
        names = []
    return names


def call_json(client, system, schema, user, max_tokens=4000):
    msg = client.messages.create(
        model=MODEL, max_tokens=max_tokens, thinking={"type": "adaptive"},
        system=system, output_config={"format": {"type": "json_schema", "schema": schema}},
        messages=[{"role": "user", "content": user}])
    if msg.stop_reason == "refusal":
        raise RuntimeError("model refused")
    return json.loads("".join(b.text for b in msg.content if b.type == "text"))


def _unescape_literals(s):
    """Fix stray unicode ESCAPES a model sometimes types as literal text instead of the character —
    e.g. it writes the 6 chars `\\U2014` (or `\\u2014`) rather than an em-dash, which then renders
    verbatim on screen. Convert `\\UXXXXXXXX` (8 hex) and `\\uXXXX`/`\\UXXXX` (4 hex) to their glyph.
    Leaves CSS escapes like `\\2014` (no u/U) and normal backslashes untouched."""
    if not s:
        return s
    def _safe(h):
        try:
            return chr(int(h, 16))
        except (ValueError, OverflowError):
            return None
    s = re.sub(r"\\U([0-9a-fA-F]{8})", lambda m: _safe(m.group(1)) or m.group(0), s)
    s = re.sub(r"\\[uU]([0-9a-fA-F]{4})", lambda m: _safe(m.group(1)) or m.group(0), s)
    return s


def no_infinite(s):
    """Neutralize infinite loops a model might slip in — they make HyperFrames' frame set
    explode ('Set maximum size exceeded'). Belt-and-suspenders to the prompt rule."""
    s = re.sub(r"repeat\s*:\s*(-1|Infinity)", "repeat:2", s)
    s = re.sub(r"\binfinite\b", "1", s)                  # CSS animation iteration-count
    return s


def sanitize_timeline_js(js):
    """Keep ONLY the tween statements. An author (esp. review_designs' re-author) sometimes returns the
    whole <script> body — re-declaring `const tl = gsap.timeline(...)` and re-registering
    window.__timelines — instead of just the tweens. The TEMPLATE already provides that scaffolding, so
    wrap() would nest a SECOND `const tl` -> a JS SyntaxError that kills the whole script: nothing on the
    timeline animates and the design renders FROZEN at its final state. Strip the scaffolding so only the
    `tl.*` motion remains."""
    if not js:
        return js
    js = js.replace("<script>", " ").replace("</script>", " ")
    js = js.replace("window.__timelines = window.__timelines || {};", "")
    js = re.sub(r"\b(?:const|let|var)\s+tl\s*=\s*gsap\.timeline\s*\([^;]*\)\s*;?", "", js)
    js = re.sub(r"window\.__timelines\s*\[[^\]]*\]\s*=\s*tl\s*;?", "", js)
    return js.strip()


def wrap(parts, dur):
    css = _unescape_literals(parts.get("css", ""))
    root = _unescape_literals(parts.get("root_html", ""))
    tljs = _unescape_literals(parts.get("timeline_js", ""))
    return (TEMPLATE.replace("%%CSS%%", no_infinite(css))
            .replace("%%ROOT%%", root)
            .replace("%%TLJS%%", no_infinite(sanitize_timeline_js(tljs)))
            .replace("%%DUR%%", f"{max(1.2, round(dur, 2))}"))


# ---- grounding: fetch + verify real facts for grounded designs (reuses the news search pattern) ----

def web_search(query, n=12):
    """One keyless general-web search (ddgs.text), retried. Specs/prices aren't always 'news'."""
    from ddgs import DDGS
    for attempt in range(3):
        try:
            res = DDGS().text(query, region="us-en", safesearch="off", max_results=n)
            if res:
                return res
        except Exception as e:
            print(f"      ddgs.text retry {attempt+1}: {e}")
        time.sleep(2 * (attempt + 1))
    return []


def gather_facts(queries):
    """Pool web (ddgs.text) + news (ddgs.news) snippets for the facts_queries; dedupe by url/title."""
    from fetch_news import news_search, norm_title
    pool, seen = [], set()
    for q in queries:
        rows = []
        for r in web_search(q, 12):
            rows.append({"title": r.get("title"), "body": r.get("body"),
                         "url": r.get("href") or r.get("url"), "source": ""})
        for a in news_search(q, 12):
            rows.append({"title": a.get("title"), "body": a.get("body"),
                         "url": a.get("url"), "source": a.get("source") or ""})
        for r in rows:
            url = (r.get("url") or "").split("?")[0].rstrip("/")
            tkey = norm_title(r.get("title"))
            key = url or tkey
            if not key or key in seen or (tkey and tkey in seen):
                continue
            seen.add(key)
            if tkey:
                seen.add(tkey)
            if not r.get("source") and "://" in (r.get("url") or ""):
                r["source"] = (r["url"]).split("/")[2]
            pool.append(r)
    return pool[:24]


SCHEMA_FACTS = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "facts": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "properties": {
                "claim": {"type": "string", "description": "what the fact is, e.g. 'DGX Spark FP4 compute'"},
                "value": {"type": "string", "description": "the EXACT value as stated, e.g. '1 PFLOP'"},
                "source": {"type": "string", "description": "outlet / site name"},
                "url": {"type": "string", "description": "source url"},
            }, "required": ["claim", "value", "source", "url"]}},
        "reason": {"type": "string"},
    }, "required": ["facts", "reason"],
}

SYSTEM_FACTS = """You extract VERIFIED facts for an on-screen b-roll DATA CARD in a tech/AI Instagram
Reel. You get the card's concept, what the creator is saying, and numbered snippets from a live web
search (title, source, snippet, url). Return `facts`: only concrete data points (numbers, specs,
prices, dates, named comparisons) that are EXPLICITLY stated in a snippet AND relevant to the concept —
each with its exact value, the source outlet, and the source url. Rules:
- ONLY include a fact a snippet literally supports. Do NOT infer, average, convert, or fill from your
  own knowledge. If the snippets don't clearly state it, leave it out.
- Prefer credible sources (mainstream tech/business press, official product pages); skip vague or
  contradictory claims.
- Return an EMPTY `facts` list if the snippets contain no solid, relevant data — grounding nothing is
  far better than grounding something wrong."""


def extract_facts(client, concept, text, pool):
    """Claude extracts only snippet-supported, relevant facts (with sources). [] if nothing solid."""
    if not pool:
        return []
    lines = []
    for k, r in enumerate(pool):
        lines.append(f"[{k}] {(r.get('source') or '?')} — {(r.get('title') or '')[:120]}\n"
                     f"      {(r.get('body') or '')[:240]}\n      {r.get('url')}")
    user = (f"Card concept: {concept}\nCreator is saying: \"{text}\"\n\n"
            f"Search snippets:\n" + "\n".join(lines) +
            "\n\nReturn `facts` = only snippet-supported, relevant data points (value + source + url).")
    try:
        out = call_json(client, SYSTEM_FACTS, SCHEMA_FACTS, user, max_tokens=3000)
    except Exception as e:
        print(f"      extract_facts failed: {e}")
        return []
    return [f for f in out.get("facts", []) if f.get("value") and f.get("url")]


# ---- fact-check gate: every factual token on a grounded card must trace to a verified fact ----

def visible_text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


SCHEMA_CHECK = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean"},
        "violations": {"type": "array", "items": {"type": "string"},
                       "description": "each on-card factual token NOT supported by the facts/transcript"},
    }, "required": ["ok", "violations"],
}

SYSTEM_CHECK = """You are a strict fact-check gate for an on-screen b-roll DATA CARD. You are given the
card's rendered TEXT (everything a viewer reads), the VERIFIED FACTS it was supposed to use (value +
source), and the transcript the creator speaks. Return ok=false and list `violations` if the card shows
ANY factual token — a number, %, price, date/year, version, spec, named comparison, or company/product
claim — that is NOT supported by the verified facts (or literally spoken in the transcript). Generic
descriptive words are fine; only flag CHECKABLE factual claims that lack a source. ok=true with empty
violations only if every factual token traces to a fact or the transcript. Be strict: an unsourced
number on screen is a violation."""


def fact_check(client, root_html, facts, text):
    facts_txt = "\n".join(f"- {f['claim']}: {f['value']} (source: {f['source']})" for f in facts) or "(none)"
    user = (f"Card visible text:\n\"{visible_text(root_html)}\"\n\nVerified facts:\n{facts_txt}\n\n"
            f"Transcript spoken here:\n\"{text}\"\n\nReturn ok + violations per the rules.")
    try:
        out = call_json(client, SYSTEM_CHECK, SCHEMA_CHECK, user, max_tokens=1500)
    except Exception as e:
        print(f"      fact_check failed ({e}) — treating as pass"); return True, []
    return bool(out.get("ok", False)), out.get("violations", []) or []


def author_one(client, dsegs, dz, today, full_transcript=""):
    """Author one design's wrapped HTML. generic -> no-facts prompt; grounded -> facts-only prompt +
    a fact-check gate (re-author once on violations, else return None to DROP the design). dsegs = the
    DESIGN-beats; dz['beat'] is this design's single 3-5s beat. full_transcript gives broader context."""
    bi = dz["beat"]
    text = (dsegs[bi]["text"].strip() if 0 <= bi < len(dsegs) else "")
    dur = dz["dur_s"]; durv = max(1.2, round(dur, 2))
    kind, mode, facts = dz["kind"], dz["mode"], dz.get("facts", [])
    style = (dz.get("style") or DESIGN_STYLE)
    if style not in SYSTEM_DESIGN_STYLE:
        style = "default"
    if mode == "grounded":
        rules = GROUNDED_RULES
        facts_txt = "\n".join(f"- {f['claim']}: {f['value']}  (source: {f['source']})" for f in facts)
        extra = f"VERIFIED FACTS (use ONLY these for any specifics):\n{facts_txt}\n\n"
    else:
        rules, extra = GENERIC_RULES, ""
    sysd = SYSTEM_DESIGN_ROLE[kind] + SYSTEM_DESIGN_STYLE[style][kind] + design_rules(style) + rules
    ctx = f"FULL REEL TRANSCRIPT (for broader context only):\n\"{full_transcript}\"\n\n" if full_transcript else ""
    base_user = (f"{ctx}"
                 f"This design covers THIS ~{durv}s moment of the reel: \"{text}\"\n"
                 f"Design concept: {dz['concept']}\n"
                 f"Today's date: {today} (use realistic current framing; never default to an old year).\n\n"
                 f"{extra}"
                 f"Composition duration DUR = {durv} seconds — pace the motion to FILL it "
                 f"(staged reveals + continuous gentle motion), don't finish in 1s.\n"
                 f"Author the css / root_html / timeline_js for this concept.")
    parts = call_json(client, sysd, SCHEMA_DESIGN, base_user, max_tokens=12000)
    if mode == "grounded":
        for attempt in range(2):
            ok, violations = fact_check(client, parts.get("root_html", ""), facts, text)
            if ok:
                break
            if attempt == 0:
                fix = (base_user + "\n\nA FACT-CHECK FAILED. These shown items are NOT supported by the "
                       "verified facts — remove or correct them, using ONLY the verified facts: "
                       + "; ".join(violations))
                parts = call_json(client, sysd, SCHEMA_DESIGN, fix, max_tokens=12000)
            else:
                return None                       # still unsourced -> drop rather than mislead
    return wrap(parts, dur)


def refresh_news(broll_dir, client):
    """BROLL_NEWS_ONLY mode: re-ask Claude for news_queries only, patch the existing plan in place
    (designs and other beat sources untouched, nothing re-rendered)."""
    path = os.path.join(broll_dir, "broll_plan.json")
    plan = json.load(open(path))
    beats = plan["beats"]
    beats_txt = "\n".join(f"[{b['i']}] {b['text']}" for b in beats)
    user = (f"Reel transcript in ~2s beats (index, text):\n\n{beats_txt}\n\n"
            f"Return news_queries for every beat index 0..{len(beats)-1} per the rules.")
    print(f"news-only refresh: re-deciding news angles for {len(beats)} beats...")
    dec = call_json(client, SYSTEM_NEWS, SCHEMA_NEWS, user, max_tokens=8000)
    nq = {d["i"]: [q for q in (d.get("news_queries") or []) if q] for d in dec.get("beats", [])}
    n_set = 0
    for b in beats:
        qs = nq.get(b["i"], [])
        b["news_queries"] = qs
        b["news_query"] = qs[0] if qs else None      # legacy field = place_broll guard
        n_set += bool(qs)
    json.dump(plan, open(path, "w"), indent=2)
    for b in beats:
        if b.get("news_queries"):
            print(f"  [{b['i']:02d}] {b['text'][:40]!r} -> {b['news_queries']}")
    print(f"news-only refresh: {n_set}/{len(beats)} beats now have news angles -> {path}")


def reauthor_existing(broll_dir, client):
    """Re-author every existing design's HTML (Pass B ONLY) from the cached broll_plan.json — no Pass A,
    no web search. Use after a TEMPLATE/prompt change (e.g. the 1080x960 band stage) to regenerate all
    design HTML for the new layout without re-planning. The plan is left unchanged; run render_designs
    afterwards. Transcript text per design comes from the plan's beats (so broll_segments.json isn't needed)."""
    plan_path = os.path.join(broll_dir, "broll_plan.json")
    plan = json.load(open(plan_path))
    design_segs = plan.get("design_beats") or plan["beats"]   # author_one indexes by dz["beat"]
    full_transcript = " ".join(s["text"] for s in plan["beats"]).strip()
    designs = plan.get("designs", [])
    today = date.today().isoformat()
    # Stamp the (possibly NEW) visual style onto the plan so author_one + render/review use it, and
    # persist it BEFORE rendering (so render_designs/review_designs read the right style even if a
    # later step is run separately). This is how a style-switch (DESIGN_STYLE=classic + reauthor) takes.
    plan["style"] = DESIGN_STYLE
    for d in designs:
        d["style"] = DESIGN_STYLE
    json.dump(plan, open(plan_path, "w"), indent=2)
    print(f"Re-authoring {len(designs)} design(s) in style={DESIGN_STYLE!r} (Pass B only)...")

    def reauthor(d):
        try:
            html = author_one(client, design_segs, d, today, full_transcript)
        except Exception as e:
            return d["id"], f"error: {e}"
        if html is None:
            return d["id"], "dropped (fact-check)"
        open(os.path.join(broll_dir, d["html"]), "w").write(html)
        return d["id"], "ok"

    with ThreadPoolExecutor(max_workers=6) as ex:
        for f in as_completed({ex.submit(reauthor, d): d for d in designs}):
            did, st = f.result()
            print(f"  d{did:02d}: {st}")
    print("re-authored -> now run render_designs.py (then review_designs.py) to render the band designs.")


def main():
    seg_json, broll_dir = sys.argv[1], sys.argv[2]
    logos_dir = sys.argv[3] if len(sys.argv) > 3 else LOGOS_DIR_DEFAULT
    client = anthropic.Anthropic()
    if os.environ.get("BROLL_REAUTHOR_ONLY"):            # re-author HTML from the cached plan (band template)
        reauthor_existing(broll_dir, client); return
    if os.environ.get("BROLL_NEWS_ONLY"):
        refresh_news(broll_dir, client); return
    seg_data = json.load(open(seg_json))
    segs = seg_data["segments"]                             # ~2s still beats, ordered i=0..N-1
    design_segs = seg_data.get("design_segments") or segs   # 3-5s design beats (fallback: still beats)
    N = len(segs); M = len(design_segs)
    full_transcript = " ".join(s["text"] for s in segs).strip()   # whole reel, for design + news context
    logos = list_logos(logos_dir)
    os.makedirs(os.path.join(broll_dir, "html"), exist_ok=True)

    # ---- Pass A: per-beat still sources + per-design-beat design blocks, over the whole reel ----
    beats_txt = "\n".join(f"[{s['i']}] ({s['dur_s']}s) {s['text']}" for s in segs)
    design_beats_txt = "\n".join(f"[{s['i']}] ({s['dur_s']}s) {s['text']}" for s in design_segs)
    userA = (f"STILL-BEATS — {N} (index, length, text):\n\n{beats_txt}\n\n"
             f"DESIGN-BEATS — {M} (index, length, text), one design per beat:\n\n{design_beats_txt}\n\n"
             f"Available company-logo filenames (return EXACT names):\n" + ", ".join(logos) +
             "\n\nReturn per-still-beat still sources for every still-beat, and one+ designs per design-beat.")
    print(f"Pass A: deciding sources for {N} beats...")
    decA = call_json(client, SYSTEM_A, SCHEMA_A, userA, max_tokens=20000)
    beat_dec = {d["i"]: d for d in decA.get("beats", [])}

    # per-beat still sources (V6 screenshot / V7 web-image / V8 logo)
    beats_out = []
    for s in segs:
        d = beat_dec.get(s["i"], {})
        nq = [q for q in (d.get("news_queries") or []) if q]
        beats_out.append({"i": s["i"], "seg_first": s["seg_first"], "seg_last": s["seg_last"],
                          "frac0": s["frac0"], "frac1": s["frac1"], "dur_s": s["dur_s"],
                          "text": s["text"], "logo": d.get("logo"),
                          "web_image_query": d.get("web_image_query"),
                          "webpage_url": d.get("webpage_url"),
                          "news_queries": nq,
                          "news_query": nq[0] if nq else None})  # legacy field = place_broll guard

    # designs ((mode,kind) -> tracks V2-V9): ONE per 3-5s design-beat -> duration = that beat's time
    today = date.today().isoformat()
    designs_out = []
    for k, dz in enumerate(decA.get("designs", [])):
        kind = dz["kind"]; mode = dz.get("mode", "generic")
        ktag = "hf" if kind == "hyperframes" else "claude"
        tag = f"{'grnd' if mode == 'grounded' else 'gen'}-{ktag}"
        bi = max(0, min(M - 1, int(dz["beat"])))
        dur = round(design_segs[bi]["dur_s"], 3)
        designs_out.append({"id": k, "kind": kind, "mode": mode, "beat": bi,
                            "concept": dz["concept"], "dur_s": dur, "style": DESIGN_STYLE,
                            "facts_queries": [q for q in (dz.get("facts_queries") or []) if q],
                            "facts": [],
                            "html": f"html/d{k:02d}-{tag}.html",
                            "mov": f"designs/d{k:02d}-{tag}.mov",
                            "mp4": f"designs/d{k:02d}-{tag}.mp4"})

    # grounding: search + verify facts for grounded designs (parallel); drop any with no facts
    grounded = [d for d in designs_out if d["mode"] == "grounded"]
    if grounded:
        print(f"Grounding: searching + verifying facts for {len(grounded)} grounded design(s)...")
        by_id = {d["id"]: d for d in designs_out}

        def ground(d):
            text = design_segs[d["beat"]]["text"].strip()
            pool = gather_facts(d["facts_queries"]) if d["facts_queries"] else []
            return d["id"], (extract_facts(client, d["concept"], text, pool) if pool else [])

        with ThreadPoolExecutor(max_workers=5) as ex:
            for f in as_completed({ex.submit(ground, d): d for d in grounded}):
                did, facts = f.result()
                by_id[did]["facts"] = facts
                print(f"  d{did:02d} grounded: {len(facts)} verified fact(s)")
        before = len(designs_out)
        designs_out = [d for d in designs_out if d["mode"] != "grounded" or d["facts"]]
        if before - len(designs_out):
            print(f"  dropped {before - len(designs_out)} grounded design(s) with no verifiable facts")

    if len(designs_out) > MAX_DESIGNS:           # honor the cap — keep grounded first (few + high-value)
        g = [d for d in designs_out if d["mode"] == "grounded"]
        designs_out = (g + [d for d in designs_out if d["mode"] != "grounded"])[:MAX_DESIGNS]

    # styled-claude twins: a brand ("classic") copy of every claude design -> its own styled-claude rows.
    # Added AFTER the cap (additive, not counted against it) and inherits the already-verified facts, so
    # it just re-authors the SAME concept in the brand theme. author_one reads d["style"]; render keys the
    # opaque bg on it; place_broll routes style==classic claude designs to styled-claude-mov/mp4.
    if STYLED_CLAUDE_TWIN:
        twins = []
        for d in designs_out:
            if d["kind"] != "claude" or (d.get("style") or DESIGN_STYLE) == STYLED_TWIN_STYLE:
                continue
            base = os.path.splitext(os.path.basename(d["html"]))[0]      # e.g. d00-gen-claude
            t = dict(d)
            t.update(id=d["id"] + 10000, style=STYLED_TWIN_STYLE, styled_twin=True,
                     html=f"html/{base}-styled.html",
                     mov=f"designs/{base}-styled.mov",
                     mp4=f"designs/{base}-styled.mp4")
            twins.append(t)
        designs_out += twins
        if twins:
            print(f"  + {len(twins)} brand-styled claude twin(s) -> styled-claude rows")

    print(f"Pass B: authoring {len(designs_out)} design(s) in parallel "
          f"(grounded ones get a fact-check gate)...")

    def author(d):
        try:
            html = author_one(client, design_segs, d, today, full_transcript)
        except Exception as e:
            print(f"  !! d{d['id']:02d} {d['mode']}/{d['kind']} author error: {e}"); return d["id"], False
        if html is None:
            return d["id"], False                # grounded design dropped by the fact-check gate
        open(os.path.join(broll_dir, d["html"]), "w").write(html)
        return d["id"], True

    kept = set()
    if designs_out:
        with ThreadPoolExecutor(max_workers=6) as ex:
            for f in as_completed({ex.submit(author, d): d for d in designs_out}):
                did, okk = f.result()
                d = next(x for x in designs_out if x["id"] == did)
                if okk:
                    kept.add(did)
                    print(f"  wrote {d['html']} ({d['mode']}/{d['kind']}, beat {d['beat']}, "
                          f"{d['dur_s']}s, {len(d['facts'])} facts)")
                else:
                    print(f"  !! dropped d{did:02d} ({d['mode']}/{d['kind']}) — fact-check/author failed")
    designs_out = [d for d in designs_out if d["id"] in kept]

    json.dump({"beats": beats_out, "design_beats": design_segs, "designs": designs_out,
               "style": DESIGN_STYLE},
              open(os.path.join(broll_dir, "broll_plan.json"), "w"), indent=2)
    nb = lambda key: sum(1 for p in beats_out if p[key])
    nd = lambda mode, kind: sum(1 for d in designs_out
                                if d["mode"] == mode and d["kind"] == kind and not d.get("styled_twin"))
    nstyled = sum(1 for d in designs_out if d.get("styled_twin"))
    print(f"\nbroll_plan.json: {N} beats | logos {nb('logo')} | web_images {nb('web_image_query')} "
          f"| screenshots {nb('webpage_url')} | news {nb('news_query')} | designs "
          f"gen[hf {nd('generic','hyperframes')} claude {nd('generic','claude')}] "
          f"grnd[hf {nd('grounded','hyperframes')} claude {nd('grounded','claude')}] "
          f"styled-claude {nstyled}")


if __name__ == "__main__":
    main()
