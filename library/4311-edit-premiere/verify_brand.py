#!/usr/bin/env python3
"""
verify_brand.py — brand-compliance edit round for the b-roll designs (runs AFTER render_designs.py and
the layout review_designs.py). Double-checks each BRAND-styled design (style != "default", i.e. the
"classic"/jakebeau_ theme) against the brand guide and fixes violations.

  python3 verify_brand.py BROLL_DIR [BRAND_GUIDE.md]     (ANTHROPIC_API_KEY for vision check + fix)

Two layers per design:
  1. DETERMINISTIC audit (no API): scans the design HTML/CSS for hard brand breaks — off-palette colors
     (anything chromatic that isn't the one rationed #0000EE), gradients, drop/text shadows, rounded
     corners, color fills. These are concrete "don'ts" from the guide and are caught with zero cost.
  2. VISION check (needs API): the rendered final frame vs the brand guide — palette, type (heavy
     lowercase Helvetica hook / Times serif voice / SF Mono labels), layout (left-aligned, 2px black
     rules, archival labels, one loud thing + one accent), the mark/cursor, and the deadpan-not-
     motivational-quote feel.
Violations from both feed a brand-FIX re-author (it may restyle — colors/fonts/sizes/alignment, remove
off-brand effects — while PRESERVING the message + the opaque white #sheet), which is re-rendered
(render_designs.render_one) and re-checked, up to BRAND_REVIEW_MAX passes (default 2). Verdicts ->
broll/brand_review.json. Degrades gracefully: no brand designs -> exit 0; no API key -> deterministic
audit only (reports, designs unchanged).

The brand guide is resolved from: $BRAND_GUIDE -> the nearest output/brand/brand-tokens.md (walking up
from BROLL_DIR and CWD) -> a baked-in spec distilled from the theme (so it works standalone).
"""
import sys, os, re, json, base64, tempfile
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from plan_broll import call_json, SCHEMA_DESIGN, wrap
from render_designs import render_one
from review_designs import last_frame, _img, sanitize_css

ALLOWED_HEX = {"ffffff", "000000", "0a0a0a", "8c8c8c", "e5e5e5", "0000ee"}  # paper/ink/body/stone/rule/link

# Fallback brand spec if no brand-tokens.md is found (kept in sync with plan_broll's classic theme).
BAKED_BRAND = """jakebeau_ brand (JJJJound x classic-HTML). PALETTE (only): paper #FFFFFF, ink #000000,
body #0A0A0A, stone #8C8C8C, rule #E5E5E5, and ONE rationed classic-web link-blue #0000EE (at most once
per frame, often zero). No other hues, NO color fills, no gradients, no drop shadows, sharp square
corners. "Bold" = scale + weight + stark INVERTED BLACK panels (white on #000), never color. TYPE (all
system): a single heavy LOWERCASE Helvetica hook (the one loud voice); Times New Roman serif for the
quieter/body voice; SF Mono for deadpan labels/tags/dates. LAYOUT: left-aligned, ragged right, lots of
whitespace; 2px black slab rules; archive-label everything (fig. 01 / no. 06 / index · ai · builds /
dates 2026.06.25); ONE loud thing + at most ONE accent per frame, never two. MARK: jakebeau_ wordmark /
jb_ monogram / underscore cursor (a blinking _ is the brand's signature motion). VOICE: lowercase,
plain, deadpan, lab-note. DON'T: two loud things at once, color fills, gradients, drop shadows, all-caps
walls, rounded corners, quote-template energy."""

BRAND_CHECK_SYS = """You are a strict BRAND-COMPLIANCE gate for an on-screen b-roll design (a 1080x960
frame, later centred in a vertical reel). You are given the BRAND GUIDE and the design's FINAL rendered
frame (the fully built-up end state). Judge ONLY brand adherence (a separate gate handles overlap/clip).
Return ok=false and list concrete `violations` for anything that breaks the brand, checking:
- COLOR: only the brand palette + the rationed link-blue #0000EE on ONE or TWO SMALL accents (a link,
  underline, keyword, index, tick, or cursor; it may fill a TINY element). Flag any OFF-palette/chromatic
  color, a gradient, a shadow, a LARGE blue/colored fill or blue background, or blue on 3+ things /
  blue that dominates the frame. A couple of small blue touches is fine — do NOT flag that.
- TYPE: a single heavy lowercase display hook (the one loud voice), serif for the quiet/body voice, mono
  for small labels. Flag wrong/ornate fonts, an ALL-CAPS wall, or two competing loud headlines.
- LAYOUT: left-aligned & ragged-right (not centered), generous whitespace, hard slab rules, archival
  mono labels (fig./no./date). Flag centering, cramped/cluttered layout, or missing archival labels.
- MARK & FEEL: the wordmark/monogram/underscore-cursor present; deadpan, archival, restrained — NOT a
  glossy or "motivational quote" template. Flag a missing mark or a try-hard/quote-template feel.
ok=true with empty violations ONLY if the frame is clearly on-brand. Be specific (what + where) so each
violation can be fixed."""

BRAND_CHECK_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean"},
        "violations": {"type": "array", "items": {"type": "string"},
                       "description": "concrete brand breaks; empty if on-brand"},
    }, "required": ["ok", "violations"],
}

BRAND_FIX_SYS = """You bring an animated HTML/CSS/GSAP b-roll design INTO compliance with the BRAND GUIDE
(a 1080x960 graphic animated by a paused GSAP timeline `tl`). You are given the brand guide, the final
rendered frame, the current page HTML, and the brand violations to fix. Return corrected `css`,
`root_html`, `timeline_js` that resolve EVERY violation and match the brand.

You MAY restyle freely to hit the brand — change colors, fonts, weights, sizes, alignment, spacing;
remove off-brand effects (gradients, shadows, rounded corners, color fills); convert a colored fill into
a stark INVERTED BLACK panel; add the missing archival labels / wordmark / cursor. But you MUST PRESERVE
THE MESSAGE: keep the design's core text and meaning (you may lightly rephrase a label into the brand's
lowercase deadpan voice, and add brand labels like `fig. 01`, a date, or `jakebeau_`).

HARD CONSTRAINTS:
- Keep the opaque white SHEET: a `#sheet` element (position:absolute; inset:0; background:#FFFFFF;) must
  remain the FIRST child (do NOT set a background on html/body; the design stays light/white).
- PALETTE: ONLY paper #FFFFFF, ink #000000, body #0A0A0A, stone #8C8C8C, rule #E5E5E5, and the #0000EE
  link-blue on ONE or TWO SMALL accents (it may fill a tiny element; never a large fill or background).
  No other colors, no gradients, no drop/text shadows, sharp square corners (no border-radius). Use
  stone grey as a deliberate secondary tone.
- TYPE (system only): ONE heavy LOWERCASE Helvetica/Arial hook; Times New Roman for the quieter/body
  voice; SF Mono (ui-monospace, Menlo, Consolas) for small labels/tags/dates. One loud thing + at most
  one accent per frame.
- MOTION stays deadpan & mechanical: HARD stepped reveals (ease:'steps(1)'/'none'), rules/panels wipe in
  hard left-to-right (scaleX 0->1, transformOrigin:'left center', steps), a FINITE blinking `_` cursor,
  then HOLD still. No fades-with-drift, no bounce, no continuous motion. Keep everything within the
  1080x960 canvas (~90px margins); no infinite loops.
You return ONLY the three parts (css, root_html, timeline_js); page boilerplate is re-added
automatically — no <html>/<head>/<script> scaffolding."""


def _find_brand_guide(broll_dir):
    """env BRAND_GUIDE -> nearest output/brand/brand-tokens.md (up from broll_dir & cwd) -> baked spec."""
    env = os.environ.get("BRAND_GUIDE")
    if env and os.path.isfile(env):
        return open(env).read(), env
    starts = [os.path.abspath(broll_dir), os.path.abspath(os.getcwd())]
    seen = set()
    for start in starts:
        d = start
        while d and d not in seen:
            seen.add(d)
            cand = os.path.join(d, "output", "brand", "brand-tokens.md")
            if os.path.isfile(cand):
                return open(cand).read(), cand
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
    return BAKED_BRAND, "(baked-in spec)"


def _norm_hex(h):
    h = h.lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return h[:6] if len(h) >= 6 else None


def deterministic_audit(html):
    """Scan the stored design HTML/CSS for hard brand breaks. Returns a list of violation strings."""
    v = []
    # off-palette colors (hex)
    bad_hex = set()
    for m in re.findall(r"#([0-9a-fA-F]{3,8})\b", html):
        h6 = _norm_hex(m)
        if not h6 or h6 in ALLOWED_HEX:
            continue
        r, g, b = h6[0:2], h6[2:4], h6[4:6]
        if r == g == b:                 # greyscale = on-brand spirit (black/white/grey)
            continue
        bad_hex.add("#" + h6)
    # off-palette colors (rgb/rgba) — flag chromatic ones (channels not all equal, and not the link blue)
    bad_rgb = set()
    for chans in re.findall(r"rgba?\(([^)]+)\)", html):
        nums = re.findall(r"[\d.]+", chans)
        if len(nums) >= 3:
            try:
                r, g, b = (int(round(float(x))) for x in nums[:3])
            except ValueError:
                continue
            if r == g == b or (r, g, b) == (0, 0, 238):
                continue
            bad_rgb.add(f"rgb({r},{g},{b})")
    if bad_hex or bad_rgb:
        v.append("off-palette color(s): " + ", ".join(sorted(bad_hex | bad_rgb)) +
                 " — only #FFFFFF/#000000/#0A0A0A/#8C8C8C/#E5E5E5 + one #0000EE accent allowed")
    # rounded corners
    for val in re.findall(r"border-radius\s*:\s*([^;}]+)", html, re.I):
        if re.search(r"[1-9]", val):
            v.append(f"rounded corners (border-radius: {val.strip()}) — brand uses sharp square corners"); break
    # shadows / gradients
    if re.search(r"box-shadow\s*:\s*(?!none)[^;}]+", html, re.I):
        v.append("box-shadow present — brand uses no drop shadows")
    if re.search(r"text-shadow\s*:\s*(?!none)[^;}]+", html, re.I):
        v.append("text-shadow present — brand uses no text shadows")
    if re.search(r"(linear|radial|conic)-gradient", html, re.I):
        v.append("gradient present — brand uses flat fills only")
    return v


def verify_one(client, dz, broll_dir, brand_guide, max_passes):
    label = os.path.splitext(os.path.basename(dz.get("html", "?")))[0]
    html_path = os.path.join(broll_dir, dz.get("html", ""))
    mp4 = os.path.join(broll_dir, dz.get("mp4", ""))
    if not os.path.isfile(html_path):
        return {"id": dz.get("id"), "label": label, "skipped": "missing html"}
    concept = dz.get("concept", "")
    fd, png = tempfile.mkstemp(suffix=".png"); os.close(fd)
    passes, fixes, final_ok, viol = 0, 0, False, []
    try:
        for p in range(max_passes):
            passes = p + 1
            det = deterministic_audit(open(html_path).read())
            vis = []
            if client and os.path.isfile(mp4) and last_frame(mp4, png):
                try:
                    out = call_json(client, BRAND_CHECK_SYS, BRAND_CHECK_SCHEMA, [
                        {"type": "text", "text": f"BRAND GUIDE:\n{brand_guide}\n\nDesign concept: \"{concept}\"."},
                        _img(png),
                        {"type": "text", "text": "Final frame of the design. List concrete brand violations "
                         "(color/type/layout/mark/feel). Empty if on-brand."}])
                    vis = out.get("violations", []) or ([] if out.get("ok") else ["off-brand (unspecified)"])
                except Exception as e:                       # e.g. no credits -> don't churn, audit-only
                    vis = [f"vision-check-skipped:{type(e).__name__}"]
            viol = det + [x for x in vis if not x.startswith("vision-check-skipped")]
            fixable = det + [x for x in vis if not x.startswith("vision-check-skipped")]
            if not fixable:
                final_ok = True; break
            if not client or p == max_passes - 1:
                break                                        # report only (no key/credits, or out of passes)
            try:                                             # brand-fix re-author
                parts = call_json(client, BRAND_FIX_SYS, SCHEMA_DESIGN, [
                    {"type": "text", "text": f"BRAND GUIDE:\n{brand_guide}"},
                    *([_img(png)] if os.path.isfile(png) else []),
                    {"type": "text", "text": "Current page HTML (return corrected css / root_html / "
                     "timeline_js only):\n\n" + open(html_path).read()},
                    {"type": "text", "text": "Brand violations to FIX:\n- " + "\n- ".join(fixable)}],
                    max_tokens=12000)
            except Exception as e:
                viol = fixable + [f"fix-skipped:{type(e).__name__}"]; break
            parts["css"] = sanitize_css(parts.get("css", ""))
            open(html_path, "w").write(wrap(parts, dz.get("dur_s", 5)))
            _, ok, info = render_one(dz, broll_dir)
            fixes += 1
            if not ok:
                viol = fixable + [f"re-render-failed:{info}"]; break
        return {"id": dz.get("id"), "label": label, "kind": dz.get("kind"), "style": dz.get("style"),
                "passes": passes, "fixes": fixes, "final_ok": final_ok, "violations": viol}
    finally:
        try:
            os.remove(png)
        except OSError:
            pass


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    broll_dir = sys.argv[1].rstrip("/")
    plan_path = os.path.join(broll_dir, "broll_plan.json")
    out_path = os.path.join(broll_dir, "brand_review.json")
    max_passes = max(1, int(os.environ.get("BRAND_REVIEW_MAX", "2")))

    def write(d, msg):
        tmp = out_path + ".tmp"; json.dump(d, open(tmp, "w"), indent=1); os.replace(tmp, out_path); print(msg)

    if not os.path.isfile(plan_path):
        print("no broll_plan.json; nothing to verify"); return
    designs = json.load(open(plan_path)).get("designs", [])
    brand = [d for d in designs if (d.get("style") or "default") != "default"]
    if not brand:
        return write({}, "no brand-styled designs (DESIGN_STYLE=default) — brand verify skipped")
    if len(sys.argv) > 2 and sys.argv[2]:
        os.environ.setdefault("BRAND_GUIDE", sys.argv[2])
    brand_guide, src = _find_brand_guide(broll_dir)
    client = None
    if os.environ.get("ANTHROPIC_API_KEY"):
        import anthropic
        client = anthropic.Anthropic()
    print(f"brand verify: {len(brand)} brand design(s) vs {src}"
          f"{'' if client else '  (no ANTHROPIC_API_KEY -> deterministic audit only)'}")

    report = {}
    for dz in brand:
        r = verify_one(client, dz, broll_dir, brand_guide, max_passes)
        report[str(dz.get("id"))] = r
        if r.get("skipped"):
            print(f"  d{(dz.get('id') or 0):02} {r['label']}: skipped ({r['skipped']})"); continue
        tag = ("ON-BRAND" if r["final_ok"] and r["fixes"] == 0 else
               "FIXED" if r["final_ok"] else "VIOLATIONS")
        print(f"  d{(dz.get('id') or 0):02} {r['label']} [{r.get('style')}]: {tag} "
              f"passes={r['passes']} fixes={r['fixes']}  {('; '.join(r['violations']))[:90]}")
    done = [r for r in report.values() if not r.get("skipped")]
    clean = sum(1 for r in done if r["final_ok"] and r["fixes"] == 0)
    fixed = sum(1 for r in done if r["final_ok"] and r["fixes"] > 0)
    bad = sum(1 for r in done if not r["final_ok"])
    write(report, f"brand review: {len(done)} design(s) — {clean} on-brand, {fixed} fixed, "
                  f"{bad} with open violations -> {out_path}")


if __name__ == "__main__":
    main()
