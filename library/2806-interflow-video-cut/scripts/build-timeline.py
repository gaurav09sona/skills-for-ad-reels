#!/usr/bin/env python3
"""
build-timeline.py — deterministic GSAP timeline generator for Interflow Video Cut.

Turns storyboard.json + public/cards/*.html into the two injected regions of
public/index.html (the copied composition-shell.html):

  <!-- INJECT-CARD-HOSTS -->   → one <div class="card-host clip"> per card
  // INJECT-TIMELINE           → per-card enter / drift / internal-anims / exit

This removes the most repetitive, bug-prone hand-authoring (slip timing,
track-index ordering, finite-repeat drift, data-anim compilation) from the
agent. What it deliberately does NOT do — because they are layout/rhythm
coupled and a wrong guess is a visible defect:

  - video #video-wrap reframes for the DYNAMIC (起伏运镜) rhythm state machine.
    Opt in per card by adding "videoBounds": {left,top,width,height} to a card
    in storyboard.json; the script then emits a reframe tween at that card's
    slip point. Cards without videoBounds leave the video where it was.

Motion as authored intent — each card carries an optional `beat` that picks its
whole arrival + on-screen life (settle / cut / hold / kinetic / montage /
footage; see BEATS). The agent assigns it by what the card MEANS, so a punchline
and a footnote no longer move the same way. Absent beat → 'settle', which is the
legacy seed-randomized slip+drift, emitted BYTE-FOR-BYTE so existing storyboards
reproduce exactly. The card's `transition` (cut / wipe / fade|slide) is now live
too and governs the departure/handoff. For 'settle', the entrance gesture and
ambient-drift axis/amplitude are still chosen deterministically from
(composition.seed + card index) — same seed → byte-identical output; change
composition.seed to reshuffle the settle rhythm. Every beat animates transform /
filter / opacity / clipPath only (never layout props), so overflow safety holds.

Usage:
  python3 build-timeline.py --work "$WORK_DIR" [--slip 0.55]

stdlib only (python3) — no third-party deps.
"""

import argparse
import json
import os
import re
import sys

# sibling module (scripts/card_shots.py): the card SHOT library (分镜预设,
# compiler presets ported from pr-to-video's blueprint layer) + the word-time
# index that resolves data-anim-at-word / atWord cues from transcript.json.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from card_shots import SHOTS, WordIndex, emit_shot  # noqa: E402

SLIP_DEFAULT = 0.55
DRIFT_PERIOD = 11  # seconds per ambient-drift leg (legacy default / fallback)
SHIMMER_PERIOD = 2.4  # seconds per highlight-sweep leg (transitions.dev shimmer)

# --- transitions.dev curve map (CSS cubic-bezier → bundled GSAP core ease) -
# transitions.dev ships pure-CSS cubic-beziers; the HyperFrames seek renderer
# only plays GSAP, and only the CORE eases are bundled (elastic/bounce/CustomEase
# are NOT). These three core eases reproduce its three signature curves faithfully:
#   cubic-bezier(.22,1,.36,1)    smooth ease-out  → 'expo.out'
#   cubic-bezier(.34,1.36,.64,1) bouncy overshoot → 'back.out(1.5)'
#   cubic-bezier(.34,3.85,.64,1) strong bouncy    → 'back.out(3)'
# Every transitions.dev-ported kind below picks from these so the motion matches.

# --- per-card motion variety (deterministic from seed + index) ------------
# Each tuple = (from-vars literal, ease, duration). All gestures land on the
# SAME resting state and animate transform+filter only — never width/height/
# margin — so the overflow contract is unaffected. Picked by (seed + i) so the
# output stays byte-reproducible while cards no longer arrive identically.
# Spring landings — `back.out(N)` overshoots the resting state then settles (a
# refined spring, no cartoon bounce). Slightly longer durations let the overshoot
# breathe. Overshoot stays inside the card's clip so overflow safety is intact.
ENTER_GESTURES = [
    ("{ opacity: 0, y: 120, filter: 'blur(16px)', scale: 0.94 }", "back.out(1.4)", 0.78),   # sink up
    ("{ opacity: 0, y: -110, filter: 'blur(14px)', scale: 0.96 }", "back.out(1.4)", 0.78),  # drop down
    ("{ opacity: 0, x: -140, filter: 'blur(14px)', scale: 0.97 }", "back.out(1.5)", 0.80),  # slide from left
    ("{ opacity: 0, x: 140, filter: 'blur(14px)', scale: 0.97 }", "back.out(1.5)", 0.80),   # slide from right
    ("{ opacity: 0, scale: 0.82, filter: 'blur(18px)' }", "back.out(1.6)", 0.82),           # zoom in
    ("{ opacity: 0, y: 70, filter: 'blur(22px)', scale: 0.975 }", "back.out(1.2)", 0.85),   # soft focus-pull
]
# Ambient drift variants — (axis, amplitude, period). Kept inside the motion
# guardrail (≤12px translate / ≤0.6° rotate, 9–14s period) so nothing pulses in
# lockstep yet nothing out-moves the speaker.
DRIFT_VARIANTS = [
    ("y", 10, 11),
    ("y", 8, 13),
    ("x", 9, 12),
    ("rotate", 0.5, 12),
    ("y", 12, 9),
]

# --- beat → lifecycle (motion as authored intent, not seed%N) ------------
# A card's `beat` picks its arrival + on-screen life. Absent → 'settle', which
# reproduces the legacy seed-randomized slip+drift BYTE-FOR-BYTE (existing
# storyboards render identically). Named beats decouple motion from the dice
# roll: the agent assigns a beat by the card's INTENT, so a punchline and a
# footnote no longer move the same way. Every beat animates transform / filter /
# opacity / clipPath only — never layout props — so overflow safety is untouched.
#   settle  — slip up + ambient drift (the calm default; seed-varied)
#   cut     — hard punch-in, no blur, then DEAD STILL (impact / serious)
#   hold    — quiet fade-in, no drift; the stillness IS the beat (quote / gravity)
#   kinetic — host snaps on, the type flies up line-by-line (hook / big statement)
#   montage — fast multi-element burst, tight stagger (proof / list / rapid-fire)
#   footage — card recedes (low rise, no drift) so the video is the star
#   slam    — children SLAM in one by one (scale 2.6→1 hard deceleration, blur
#             clear), then DEAD STILL — the beat-level word-slam for hook cards.
#             Impact-family: counts toward the ≤3 whole-film impact budget.
BEATS = ("settle", "cut", "hold", "kinetic", "montage", "footage", "slam")


def _drift_repeat(period, ds, comp_dur):
    """GSAP `repeat:` for a yoyo ambient drift that STARTS at `ds` and must END
    within `comp_dur` — never past the composition (else the GSAP timeline runs
    longer than the comp and the preview studio shows a black tail after content;
    the render is hard-capped by #stage data-duration but the preview is not).
    Returns None when even one full cycle won't fit (the card is too short/late
    to drift) → caller skips the drift entirely."""
    n = int((comp_dur - ds) // period)   # whole yoyo cycles that fit from ds→end
    return n - 1 if n >= 1 else None     # repeat = cycles-1; None = skip drift


def emit_enter_drift(beat, cid, seed, i, ds, comp_dur):
    """GSAP lines for a card's arrival + on-screen life, branched by beat.
    Always emits the visibility:visible set first. 'settle'/absent/unknown
    falls through to the legacy seed-randomized path (kept byte-identical)."""
    host = f'.card-host[data-card-id="{cid}"]'
    root = f'.card[data-card-id="{cid}"] .root'
    out = [f"    tl.set('{host}', {{ visibility: 'visible' }}, {ds:.4f});"]
    if beat == "cut":
        # hard punch-in with a spring tick (overshoot below 1 then settle) — lands alive, still sharp
        out.append(
            f"    tl.fromTo('{host}', {{ opacity: 0, scale: 1.08 }}, "
            f"{{ opacity: 1, scale: 1, duration: 0.26, ease: 'back.out(2.6)' }}, {ds:.4f});")
        return out
    if beat == "hold":
        # quiet fade + barely-there scale spring, then dead still (stillness is the beat)
        out.append(
            f"    tl.fromTo('{host}', {{ opacity: 0, scale: 0.985 }}, "
            f"{{ opacity: 1, scale: 1, duration: 0.72, ease: 'back.out(1.1)' }}, {ds:.4f});")
        return out
    if beat == "kinetic":
        # type springs up line-by-line (overshoot+settle) + a slow follow-through so it never freezes.
        # fromTo (NOT from) — from() is not seek-safe; the renderer captures by seeking and from()
        # snaps to the end state (no animation). fromTo with explicit start+end always replays.
        out.append(f"    tl.set('{host}', {{ opacity: 1 }}, {ds:.4f});")
        out.append(
            f"    tl.fromTo('{root} > *', {{ opacity: 0, yPercent: 80, filter: 'blur(8px)' }}, "
            f"{{ opacity: 1, yPercent: 0, filter: 'blur(0px)', "
            f"duration: 0.62, ease: 'back.out(2)', stagger: 0.07 }}, {ds:.4f});")
        rep = _drift_repeat(12, ds, comp_dur)
        if rep is not None:
            out.append(
                f"    tl.to('{root}', {{ y: '+=7', duration: 12, ease: 'sine.inOut', "
                f"repeat: {rep}, yoyo: true }}, {ds:.4f});")
        return out
    if beat == "montage":
        # fast spring burst (overshoot stagger) + gentle follow-through drift. fromTo for seek-safety.
        out.append(f"    tl.set('{host}', {{ opacity: 1 }}, {ds:.4f});")
        out.append(
            f"    tl.fromTo('{root} > *', {{ opacity: 0, scale: 0.86, y: 22 }}, "
            f"{{ opacity: 1, scale: 1, y: 0, "
            f"duration: 0.42, ease: 'back.out(2.2)', stagger: 0.06 }}, {ds:.4f});")
        rep = _drift_repeat(11, ds, comp_dur)
        if rep is not None:
            out.append(
                f"    tl.to('{root}', {{ y: '+=6', duration: 11, ease: 'sine.inOut', "
                f"repeat: {rep}, yoyo: true }}, {ds:.4f});")
        return out
    if beat == "footage":
        out.append(
            f"    tl.fromTo('{host}', {{ opacity: 0, y: 28 }}, "
            f"{{ opacity: 1, y: 0, duration: 0.72, ease: 'back.out(1.2)' }}, {ds:.4f});")
        return out
    if beat == "slam":
        # SLAM DNA: hard deceleration (power4.out), one actor at a time
        # (stagger 0.3 ≈ the spoken-emphasis pulse), then DEAD STILL — no
        # drift; the stillness after landing is what makes the hit read.
        # Children overshoot the host during entry (scale 2.6) — clipped by
        # .clip, intended; best in fullscreen / whiteboard zones.
        out.append(f"    tl.set('{host}', {{ opacity: 1 }}, {ds:.4f});")
        out.append(
            f"    tl.fromTo('{root} > *', {{ opacity: 0, scale: 2.6, filter: 'blur(12px)' }}, "
            f"{{ opacity: 1, scale: 1, filter: 'blur(0px)', "
            f"duration: 0.4, ease: 'power4.out', stagger: 0.3 }}, {ds:.4f});")
        return out
    # 'settle' / absent / unknown → legacy seed-randomized slip + ambient drift.
    # These two statements MUST stay byte-identical to the pre-beat generator.
    g_from, g_ease, g_dur = ENTER_GESTURES[(seed + i) % len(ENTER_GESTURES)]
    out.append(
        f"    tl.fromTo('{host}', "
        f"{g_from}, "
        f"{{ opacity: 1, x: 0, y: 0, filter: 'blur(0px)', scale: 1, duration: {g_dur}, ease: '{g_ease}' }}, {ds:.4f});")
    d_axis, d_amp, d_period = DRIFT_VARIANTS[(seed + i) % len(DRIFT_VARIANTS)]
    if d_axis == "rotate":
        d_prop = f"rotation: '+={d_amp}'"
    elif d_axis == "x":
        d_prop = f"x: '+={d_amp}'"
    else:
        d_prop = f"y: '+={d_amp}'"
    rep = _drift_repeat(d_period, ds, comp_dur)
    if rep is not None:
        out.append(
            f"    tl.to('{root}', "
            f"{{ {d_prop}, duration: {d_period}, ease: 'sine.inOut', repeat: {rep}, yoyo: true }}, {ds:.4f});")
    return out


def emit_exit(transition, cid, exit_t, end, fps, shard_seed=0, flash_color=None):
    """GSAP lines for a card's departure, branched by `transition` (now live).
    cut = hard frame boundary, wipe = clip sweep, else (fade/slide/absent) =
    the legacy silky slip-up + blur (kept byte-identical). Impact-kit exits
    (shatter / blinds / flash-cut / punch) need the __ik* helpers, which gen()
    prepends once; shard layout is seeded per card → byte-reproducible."""
    host = f'.card-host[data-card-id="{cid}"]'
    safe = cid.replace("-", "_")
    if transition == "shatter":
        # card breaks into seeded triangle shards that fly out with gravity.
        # Occupies the card's last ~1s — needs end-start ≥ 1.6s to read.
        t0 = q(end - 0.95, fps)
        var = f"__sh_{safe}"
        return [
            f"    var {var} = __ikShards('{host}', {shard_seed}, 5, 4);",
            f"    if ({var}) {{",
            f"      tl.set({var}.src, {{ opacity: 0 }}, {t0:.4f});",
            f"      tl.set({var}.layer, {{ visibility: 'visible' }}, {t0:.4f});",
            f"      {var}.shards.forEach(function(s){{ var dx = s.cx - 0.5, dy = s.cy - 0.5, d = {t0:.4f} + Math.hypot(dx, dy) * 0.16;",
            f"        tl.to(s.el, {{ x: dx * (420 + 320 * s.r), rotation: (s.r - 0.5) * 80, duration: 0.8, ease: 'power1.out' }}, d);",
            f"        tl.to(s.el, {{ y: dy * 180 + 200 + 260 * s.r, duration: 0.8, ease: 'power2.in' }}, d);",
            f"        tl.to(s.el, {{ opacity: 0, filter: 'blur(4px)', duration: 0.45, ease: 'power1.in' }}, d + 0.3); }});",
            f"    }} else {{ tl.to('{host}', {{ opacity: 0, duration: 0.4, ease: 'power2.in' }}, {q(end - 0.4, fps):.4f}); }}",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    if transition == "blinds":
        # vertical strips slide down out of the clipped host, staggered.
        t0 = q(end - 0.85, fps)
        var = f"__bl_{safe}"
        return [
            f"    var {var} = __ikStrips('{host}', 7);",
            f"    if ({var}) {{ tl.set({var}.src, {{ opacity: 0 }}, {t0:.4f}); tl.set({var}.layer, {{ visibility: 'visible' }}, {t0:.4f});",
            f"      tl.to({var}.strips, {{ yPercent: 106, duration: 0.5, ease: 'power3.in', stagger: 0.05 }}, {t0:.4f}); }}",
            f"    else {{ tl.to('{host}', {{ opacity: 0, duration: 0.4, ease: 'power2.in' }}, {q(end - 0.4, fps):.4f}); }}",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    if transition == "flash-cut":
        # 2-frame warm flash (#FFF4E6, never pure white) then a hard boundary —
        # the anime impact frame. Next card's startSec should = this endSec.
        t0 = q(end - 0.15, fps)
        var = f"__fl_{safe}"
        # tone-aware flash: ink on light boards, warm white on dark. The color
        # arg is emitted ONLY when non-default so existing outputs stay
        # byte-identical (test-build-timeline.py reproducibility).
        flash_arg = f", '{flash_color}'" if flash_color else ""
        return [
            f"    var {var} = __ikFlash('{host}'{flash_arg});",
            f"    if ({var}) {{ tl.set({var}, {{ opacity: 0.9 }}, {t0:.4f}); tl.to({var}, {{ opacity: 0, duration: 0.1, ease: 'power1.out' }}, {t0:.4f} + 0.033); }}",
            f"    tl.set('{host} > .card', {{ opacity: 0 }}, {t0:.4f} + 0.033);",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    if transition == "punch":
        # camera punch: zoom INTO the card + defocus, gone. Chapter hard-shift.
        t0 = q(end - 0.42, fps)
        return [
            f"    tl.to('{host}', {{ scale: 1.16, filter: 'blur(10px)', opacity: 0, duration: 0.38, ease: 'power4.in' }}, {t0:.4f});",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    if transition == "cut":
        return [f"    tl.set('{host}', {{ opacity: 0, visibility: 'hidden' }}, {q(end, fps):.4f});"]
    if transition == "wipe":
        return [
            f"    tl.to('{host}', {{ clipPath: 'inset(0 0 0 100%)', duration: 0.45, ease: 'power3.inOut' }}, {exit_t:.4f});",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    if transition == "page":
        # transitions.dev "page side-by-side": the outgoing card is pushed off to
        # the left + blurs (slideshow handoff). The incoming card's beat slides it
        # in over the slip overlap, so the pair reads as one directional push.
        return [
            f"    tl.to('{host}', {{ xPercent: -45, opacity: 0, filter: 'blur(6px)', duration: 0.5, ease: 'expo.out' }}, {exit_t:.4f});",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    if transition == "reveal":
        # transitions.dev "panel close": the outgoing card scales down + cross-blurs
        # away (recedes), letting the next card reveal underneath it.
        return [
            f"    tl.to('{host}', {{ scale: 0.96, opacity: 0, filter: 'blur(6px)', duration: 0.5, ease: 'expo.out' }}, {exit_t:.4f});",
            f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
        ]
    return [
        # split: opacity fades FAST & clean (so the outgoing card doesn't linger and collide with
        # the incoming one during the slip overlap), while the transform keeps the back.in anticipation.
        f"    tl.to('{host}', {{ opacity: 0, duration: 0.4, ease: 'power2.in' }}, {exit_t:.4f});",
        f"    tl.to('{host}', "
        f"{{ y: -96, filter: 'blur(10px)', duration: 0.55, ease: 'back.in(1.5)' }}, {exit_t:.4f});",
        f"    tl.set('{host}', {{ visibility: 'hidden' }}, {q(end, fps):.4f});",
    ]


# --- impact-kit runtime helpers (emitted ONCE when any card uses them) ----
# Deterministic: shard geometry comes from a mulberry32 PRNG seeded per card
# (composition.seed + card index), built at LOAD time — the DOM is static
# before the timeline plays, so seeking to any frame reproduces exactly.
# Clones force .char/.word/.line/.digit/.caret to their LANDED state (opacity
# 1, no blur): those children are hidden until their tween runs, and tweens
# only bind the ORIGINAL elements — without this, a card that typed its text
# would shatter into blank shards.
IMPACT_TRANSITIONS = ("shatter", "blinds", "flash-cut")
IMPACT_HELPERS = """    // ── impact-motion kit helpers (generated once; seeded, seek-safe) ──
    function __ikRand(seed){var a=seed>>>0;return function(){a|=0;a=(a+0x6D2B79F5)|0;var t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};}
    function __ikLand(node){node.querySelectorAll('.char,.word,.line,.digit,.caret').forEach(function(el){el.style.opacity='1';el.style.filter='none';});
      node.querySelectorAll('.mask-line > .inner').forEach(function(el){el.style.transform='none';});
      node.querySelectorAll('[data-anim="ink-bleed"]').forEach(function(el){el.style.clipPath='none';});
      return node;}
    function __ikLayer(host){var l=document.createElement('div');l.style.cssText='position:absolute;inset:0;visibility:hidden;pointer-events:none;';host.appendChild(l);return l;}
    function __ikShards(hostSel,seed,cols,rows){var host=document.querySelector(hostSel);if(!host)return null;var src=host.firstElementChild;if(!src)return null;var layer=__ikLayer(host);var rand=__ikRand(seed);var px=[],py=[],r,c;
      for(r=0;r<=rows;r++){px[r]=[];py[r]=[];for(c=0;c<=cols;c++){px[r][c]=c/cols*100+((c===0||c===cols)?0:(rand()-0.5)*(100/cols)*0.7);py[r][c]=r/rows*100+((r===0||r===rows)?0:(rand()-0.5)*(100/rows)*0.7);}}
      var out=[];for(r=0;r<rows;r++)for(c=0;c<cols;c++){var A=[px[r][c],py[r][c]],B=[px[r][c+1],py[r][c+1]],C=[px[r+1][c+1],py[r+1][c+1]],D=[px[r+1][c],py[r+1][c]];
        var ts=rand()<0.5?[[A,B,C],[A,C,D]]:[[A,B,D],[B,C,D]];
        for(var k=0;k<2;k++){var t=ts[k],d=document.createElement('div');d.style.cssText='position:absolute;inset:0;will-change:transform,opacity;';
          d.style.clipPath='polygon('+t.map(function(p){return p[0].toFixed(2)+'% '+p[1].toFixed(2)+'%';}).join(',')+')';
          d.appendChild(__ikLand(src.cloneNode(true)));layer.appendChild(d);
          out.push({el:d,cx:(t[0][0]+t[1][0]+t[2][0])/300,cy:(t[0][1]+t[1][1]+t[2][1])/300,r:rand()});}}
      return{src:src,layer:layer,shards:out};}
    function __ikStrips(hostSel,n){var host=document.querySelector(hostSel);if(!host)return null;var src=host.firstElementChild;if(!src)return null;var layer=__ikLayer(host);var out=[];
      for(var i=0;i<n;i++){var d=document.createElement('div');d.style.cssText='position:absolute;inset:0;will-change:transform;';var L=i/n*100,R=(i+1)/n*100;
        d.style.clipPath='polygon('+L+'% 0%,'+R+'% 0%,'+R+'% 100%,'+L+'% 100%)';d.appendChild(__ikLand(src.cloneNode(true)));layer.appendChild(d);out.push(d);}
      return{src:src,layer:layer,strips:out};}
    function __ikFlash(hostSel,color){var host=document.querySelector(hostSel);if(!host)return null;var f=document.createElement('div');f.style.cssText='position:absolute;inset:0;background:'+(color||'#FFF4E6')+';opacity:0;pointer-events:none;z-index:99;';host.appendChild(f);return f;}
    function __ikGlitch(hostSel){var host=document.querySelector(hostSel);if(!host)return null;var src=host.firstElementChild;if(!src)return null;
      function mk(flt){var w=document.createElement('div');w.style.cssText='position:absolute;inset:0;pointer-events:none;opacity:0;mix-blend-mode:screen;will-change:transform,opacity;filter:'+flt+';';w.appendChild(__ikLand(src.cloneNode(true)));host.appendChild(w);return w;}
      return{a:mk('saturate(6) hue-rotate(-70deg)'),b:mk('saturate(6) hue-rotate(140deg)')};}
"""

# --- markers in the shell -------------------------------------------------
HOSTS_MARKER = "<!-- INJECT-CARD-HOSTS -->"
TL_MARKER = "// INJECT-TIMELINE"
HOSTS_BEGIN = "<!-- BEGIN-CARD-HOSTS (generated by build-timeline.py) -->"
HOSTS_END = "<!-- END-CARD-HOSTS -->"
TL_BEGIN = "// BEGIN-TIMELINE (generated by build-timeline.py)"
TL_END = "// END-TIMELINE"
BG_MARKER = "<!-- INJECT-BACKGROUND -->"
BG_BEGIN = "<!-- BEGIN-BACKGROUND (generated by build-timeline.py) -->"
BG_END = "<!-- END-BACKGROUND -->"


def q(t, fps):
    """Quantize an absolute second to the frame grid, 4 decimals."""
    return round(round(t * fps) / fps, 4)


def fnum(x):
    """Format a number without a trailing .0 when it is integral."""
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return str(x)


# --- zone → card-host bounds ---------------------------------------------
def zone_bounds(zone, W, H):
    portrait = H >= W
    if zone == "fullscreen" or zone == "video-overlay":
        return (0, 0, W, H)
    if zone == "lower-third":
        return (0, round(H * 0.70), W, round(H * 0.30))
    if zone == "whiteboard-area":
        if portrait:
            return (0, round(H * 0.55), W, round(H * 0.45))
        return (40, 40, W - 80, H - 80)
    if zone == "side-panel":
        if portrait:
            return (0, round(H * 0.60), W, round(H * 0.40))
        return (round(W * 0.58), 0, round(W * 0.42), H)
    # unknown zone → fullscreen, safest
    return (0, 0, W, H)


# --- data-anim extraction -------------------------------------------------
ANIM_TAG_RE = re.compile(r"<[^>]*\bdata-anim\b[^>]*>", re.IGNORECASE)
# Match attrs in either quote style: name="…" OR name='…' (backref \2 closes it).
ATTR_RE = re.compile(r"""([a-zA-Z0-9\-]+)\s*=\s*(["'])(.*?)\2""")


def extract_anims(card_html):
    """Return a list of dicts, one per element carrying data-anim attributes."""
    out = []
    for tag in ANIM_TAG_RE.findall(card_html):
        attrs = {k.lower(): v for k, _q, v in ATTR_RE.findall(tag)}
        if "data-anim" not in attrs:
            continue
        if "id" not in attrs:
            # without an id we can't target it; skip (the lifecycle still runs)
            continue
        out.append(attrs)
    return out


def compile_anim(card_id, a, fps, comp_dur):
    """Map one element's data-anim attrs to GSAP statement(s). Returns a string."""
    sel = f".card[data-card-id=\"{card_id}\"] #{a['id']}"
    kind = a.get("data-anim", "settle")
    at = float(a.get("data-anim-at", 0.3) or 0.3)
    dur = float(a.get("data-anim-duration", 0.5) or 0.5)
    stag = float(a.get("data-anim-stagger", 0.04) or 0.04)
    # T is absolute = card.startSec + at; caller passes card_start via closure-less arg
    return _emit(kind, sel, at, dur, stag, a, comp_dur, card_id)


def _emit(kind, sel, at, dur, stag, a, comp_dur, card_id=None):
    """Return the GSAP statement template with a {T} placeholder for abs time."""
    s = sel.replace("\\", "\\\\")
    if kind == "fade-in":
        return f"tl.fromTo('{s}', {{ opacity: 0 }}, {{ opacity: 1, duration: {dur}, ease: 'expo.out' }}, {{T}});"
    if kind == "fade-out":
        return f"tl.to('{s}', {{ opacity: 0, duration: {dur}, ease: 'power2.in' }}, {{T}});"
    if kind == "slide-in":
        return f"tl.fromTo('{s}', {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: {dur}, ease: 'back.out(1.5)' }}, {{T}});"
    if kind == "kinetic-chars":
        return (f"tl.fromTo('{s} .char', {{ opacity: 0, y: 16, scale: 0.9 }}, "
                f"{{ opacity: 1, y: 0, scale: 1, duration: {dur}, ease: 'back.out(2)', stagger: {stag} }}, {{T}});")
    if kind == "grow-x":
        w = a.get("data-anim-target-w", "420")
        return f"tl.fromTo('{s}', {{ width: 0 }}, {{ width: {w}, duration: {dur}, ease: 'expo.out' }}, {{T}});"
    if kind == "grow-y":
        h = a.get("data-anim-target-h", "120")
        return f"tl.fromTo('{s}', {{ height: 0 }}, {{ height: {h}, duration: {dur}, ease: 'expo.out' }}, {{T}});"
    if kind == "scale-pop":
        return f"tl.fromTo('{s}', {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: {dur}, ease: 'back.out(2.2)' }}, {{T}});"
    if kind == "mask-reveal":
        return f"tl.fromTo('{s}', {{ clipPath: 'inset(0 100% 0 0)' }}, {{ clipPath: 'inset(0 0 0 0)', duration: {dur}, ease: 'power3.inOut' }}, {{T}});"
    if kind == "count-up":
        frm = a.get("data-anim-from", "0")
        to = a.get("data-anim-to", "100")
        fmt = a.get("data-anim-fmt", "")
        return (f"(function(){{const o={{v:{frm}}};tl.to(o,{{v:{to},duration:{dur},ease:'power2.out',"
                f"onUpdate:function(){{const el=document.querySelector('{s}');if(el)el.textContent=__fmt(o.v,'{fmt}');}}}},{{T}});}})();")
    if kind == "draw-path":
        return (f"(function(){{const el=document.querySelector('{s}');if(!el)return;const L=el.getTotalLength();"
                f"tl.set('{s}',{{strokeDasharray:L,strokeDashoffset:L}},{{T}});"
                f"tl.to('{s}',{{strokeDashoffset:0,duration:{dur},ease:'power2.inOut'}},{{T}});}})();")
    if kind == "drift":
        # ambient loop, no entrance; axis y (default) / x / rotate, amp tiny.
        rep = f"Math.ceil(compDurationSec / {DRIFT_PERIOD})"
        axis = a.get("data-anim-axis", "y")
        amp = a.get("data-anim-amp", "10")
        if axis == "rotate":
            prop = "rotation: '+=0.6'"
        elif axis == "x":
            prop = f"x: '+={amp}'"
        else:
            prop = f"y: '+={amp}'"
        return (f"tl.to('{s}', {{ {prop}, duration: {DRIFT_PERIOD}, ease: 'sine.inOut', "
                f"repeat: {rep}, yoyo: true }}, {{T}});")
    if kind == "parallax-in":
        rep = f"Math.ceil(compDurationSec / {DRIFT_PERIOD})"
        return (f"tl.fromTo('{s}', {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: {dur}, ease: 'expo.out' }}, {{T}}); "
                f"tl.to('{s}', {{ y: '+=8', duration: {DRIFT_PERIOD}, ease: 'sine.inOut', repeat: {rep}, yoyo: true }}, {{T_END}});")
    # ── transitions.dev-ported component effects (additive; seek-safe GSAP) ──
    # All animate transform / filter / opacity / backgroundPosition only, so the
    # overflow contract is intact. Curves picked from the map at the top of file.
    if kind == "digit-flip":
        # transitions.dev "number pop-in": each digit flips up with blur, bouncy
        # overshoot, staggered. Element needs <span class="digit">N</span> children.
        return (f"tl.fromTo('{s} .digit', {{ opacity: 0, yPercent: 60, filter: 'blur(8px)' }}, "
                f"{{ opacity: 1, yPercent: 0, filter: 'blur(0px)', duration: {dur}, "
                f"ease: 'back.out(1.5)', stagger: {stag} }}, {{T}});")
    if kind == "blur-swap":
        # transitions.dev "text states swap": in-place blurred vertical reveal.
        return (f"tl.fromTo('{s}', {{ opacity: 0, y: 8, filter: 'blur(3px)' }}, "
                f"{{ opacity: 1, y: 0, filter: 'blur(0px)', duration: {dur}, ease: 'expo.out' }}, {{T}});")
    if kind == "lines-reveal":
        # transitions.dev "texts reveal": stacked lines rise with blur + stagger.
        # Element needs <span class="line">…</span> (or block) children.
        return (f"tl.fromTo('{s} .line', {{ opacity: 0, y: 14, filter: 'blur(6px)' }}, "
                f"{{ opacity: 1, y: 0, filter: 'blur(0px)', duration: {dur}, "
                f"ease: 'expo.out', stagger: {stag} }}, {{T}});")
    if kind == "badge-pop":
        # transitions.dev "notification badge": diagonal slide + pop, strong bounce.
        return (f"tl.fromTo('{s}', {{ opacity: 0, x: -8, y: 8, scale: 0.5, filter: 'blur(2px)' }}, "
                f"{{ opacity: 1, x: 0, y: 0, scale: 1, filter: 'blur(0px)', duration: {dur}, "
                f"ease: 'back.out(2.4)' }}, {{T}});")
    if kind == "check-draw":
        # transitions.dev "success check": stroke-draw the <path> then a small Y-bob
        # settle. {T_END} is filled by gen() with the draw-completion time.
        return (f"(function(){{const el=document.querySelector('{s}');if(!el)return;const L=el.getTotalLength();"
                f"tl.set('{s}',{{strokeDasharray:L,strokeDashoffset:L}},{{T}});"
                f"tl.to('{s}',{{strokeDashoffset:0,duration:{dur},ease:'power2.out'}},{{T}});"
                f"tl.to('{s}',{{y:'-=4',duration:0.18,ease:'sine.inOut',yoyo:true,repeat:1}},{{T_END}});}})();")
    if kind == "icon-swap":
        # transitions.dev "icon swap": cross-fade two icons with blur + scale.
        # Element needs a .icon-from (leaving) and a .icon-to (arriving) child.
        return (f"tl.to('{s} .icon-from', {{ opacity: 0, scale: 0.6, filter: 'blur(4px)', "
                f"duration: {dur}, ease: 'expo.out' }}, {{T}}); "
                f"tl.fromTo('{s} .icon-to', {{ opacity: 0, scale: 1.4, filter: 'blur(4px)' }}, "
                f"{{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: {dur}, ease: 'expo.out' }}, {{T}});")
    if kind == "shimmer":
        # transitions.dev "shimmer text": a highlight band sweeps across the element.
        # Card CSS must set a gradient bg + background-clip:text (see the ref). Finite
        # repeat sized to the comp; the card-host .clip gates it to this card's window.
        rep = f"Math.ceil(compDurationSec / {SHIMMER_PERIOD})"
        return (f"tl.fromTo('{s}', {{ backgroundPositionX: '180%' }}, "
                f"{{ backgroundPositionX: '-80%', duration: {SHIMMER_PERIOD}, ease: 'sine.inOut', "
                f"repeat: {rep}, yoyo: true }}, {{T}});")
    # ── impact-motion kit (炸裂族) — hard-arrival effects validated in
    # references/impact-motion/playground.html; statements mirror it verbatim.
    # All seek-safe: fromTo + finite repeats + transform/filter/opacity only.
    if kind == "type-on":
        # hard stepped typing (chars appear instantly, no fade) + optional
        # <span class="caret"> LAST child: stepped advance + finite blink.
        # Element needs <span class="char"> runs (monospace recommended).
        stag_t = float(a.get("data-anim-stagger", 0.055) or 0.055)
        return (f"(function(){{var el=document.querySelector('{s}');if(!el)return;"
                f"var ch=el.querySelectorAll('.char');var n=ch.length;if(!n)return;"
                f"tl.fromTo(ch,{{opacity:0}},{{opacity:1,duration:0.001,ease:'none',stagger:{stag_t}}},{{T}});"
                f"var ca=el.querySelector('.caret');if(ca){{"
                f"var w=(ch[n-1].offsetLeft+ch[n-1].offsetWidth)-ch[0].offsetLeft;"
                f"tl.fromTo(ca,{{x:-w}},{{x:0,duration:n*{stag_t},ease:'steps('+n+')'}},{{T}});"
                f"tl.fromTo(ca,{{opacity:1}},{{opacity:0,duration:0.45,ease:'steps(1)',repeat:5,yoyo:true}},{{T}}+n*{stag_t}+0.1);}}}})();")
    if kind == "char-scramble":
        # glyph decode: chars cycle a deterministic pool then lock left→right.
        # Whole element text is rewritten; set data-final for the target text
        # (defaults to the element's own text content).
        dur_cs = float(a.get("data-anim-duration", 1.1) or 1.1)
        return (f"(function(){{var el=document.querySelector('{s}');if(!el)return;"
                f"var F=el.dataset.final||el.textContent;var P='█▓▒░<>/|=+*#';var st={{p:0}};el.textContent='';"
                f"tl.to(st,{{p:1,duration:{dur_cs},ease:'none',onUpdate:function(){{"
                f"var h=st.p*(F.length+3);var o='';for(var i=0;i<F.length;i++){{"
                f"if(i<h-3)o+=F[i];else if(i<h)o+=P[(i*7+Math.floor(st.p*{dur_cs}*30)*3)%P.length];}}"
                f"el.textContent=o||' ';}}}},{{T}});}})();")
    if kind == "word-slam":
        # per-word slam: scale 3→1 hard deceleration, no bounce. Element needs
        # <span class="word"> children. Pair ONE 'shake' at the last landing.
        stag_w = float(a.get("data-anim-stagger", 0.34) or 0.34)
        dur_w = float(a.get("data-anim-duration", 0.34) or 0.34)
        return (f"tl.fromTo('{s} .word', {{ opacity: 0, scale: 3, filter: 'blur(14px)' }}, "
                f"{{ opacity: 1, scale: 1, filter: 'blur(0px)', duration: {dur_w}, "
                f"ease: 'power4.out', stagger: {stag_w} }}, {{T}});")
    if kind == "shake":
        # impact shake — FIXED keyframes (deterministic, never random); amp ≤1.5.
        amp = float(a.get("data-anim-amp", "1") or 1)
        kf = (f"[{{x:{-7*amp:.2f},y:{4*amp:.2f},rotation:{-0.5*amp:.2f},duration:0.05}},"
              f"{{x:{6*amp:.2f},y:{-3*amp:.2f},rotation:{0.4*amp:.2f},duration:0.05}},"
              f"{{x:{-4*amp:.2f},y:{2*amp:.2f},rotation:{-0.25*amp:.2f},duration:0.05}},"
              f"{{x:{2*amp:.2f},y:{-1*amp:.2f},rotation:{0.1*amp:.2f},duration:0.05}},"
              f"{{x:0,y:0,rotation:0,duration:0.06}}]")
        return f"tl.to('{s}', {{ keyframes: {kf}, ease: 'none' }}, {{T}});"
    if kind == "light-sweep":
        # one-shot specular band. Element needs a .sweep overlay child (skewed
        # gradient band, width ~42%, CSS transform translateX(-180%) parked).
        dur_ls = float(a.get("data-anim-duration", 0.9) or 0.9)
        # x:0 clears the pixel residue from the parked CSS translateX(-180%)
        # (computed matrix loses the % unit) — else the band sweeps off-target.
        return (f"tl.fromTo('{s} .sweep', {{ x: 0, xPercent: -110 }}, "
                f"{{ xPercent: 260, duration: {dur_ls}, ease: 'power2.inOut' }}, {{T}});")
    if kind == "stamp":
        # rubber-stamp landing: rotated slam + press-in settle (lands at -2°).
        return (f"tl.fromTo('{s}', {{ opacity: 0, scale: 2.1, rotation: -9 }}, "
                f"{{ opacity: 1, scale: 1, rotation: -2, duration: 0.3, ease: 'power4.out' }}, {{T}}); "
                f"tl.to('{s}', {{ scale: 0.97, duration: 0.09, ease: 'sine.inOut', yoyo: true, repeat: 1 }}, {{T}}+0.3);")
    # ── impact-motion kit v2 (feasibility-reviewed; see impact-motion.md) ──
    if kind == "mask-lines":
        # per-line masked rise. Card HTML: <span class="mask-line"><span class="inner">…
        # mask-line is overflow:hidden; card CSS parks .inner at translateY(110%).
        # No blur on .inner — it's clipped by the mask anyway.
        stag_m = float(a.get("data-anim-stagger", 0.09) or 0.09)
        dur_m = float(a.get("data-anim-duration", 0.7) or 0.7)
        # y:0 in the from clears the PIXEL residue GSAP parses from the card's
        # parked CSS transform (computed matrix loses the % unit) — without it
        # the lines stay displaced by that pixel amount forever.
        return (f"tl.fromTo('{s} .mask-line > .inner', {{ y: 0, yPercent: 110 }}, "
                f"{{ yPercent: 0, duration: {dur_m}, ease: 'expo.out', stagger: {stag_m} }}, {{T}});")
    if kind == "magnetic-assemble":
        # chars fly in from DETERMINISTIC scattered offsets (golden-angle from
        # index — no PRNG needed) and converge. Needs <span class="char">
        # children with display:inline-block. Cap ~30 chars.
        stag_g = float(a.get("data-anim-stagger", 0.03) or 0.03)
        dur_g = float(a.get("data-anim-duration", 0.55) or 0.55)
        return (f"(function(){{var ch=document.querySelectorAll('{s} .char');"
                f"ch.forEach(function(c,i){{var an=i*137.5*Math.PI/180,r=80+((i*7)%40);"
                f"tl.fromTo(c,{{x:Math.cos(an)*r,y:Math.sin(an)*r,opacity:0,rotation:((i%2)*2-1)*(12+(i*13)%20)}},"
                f"{{x:0,y:0,opacity:1,rotation:0,duration:{dur_g},ease:'expo.out'}},{{T}}+i*{stag_g});}});}})();")
    if kind == "ink-bleed":
        # clip-path circle grow reveal (paper styles). BOTH endpoint strings are
        # built from the same (X,Y) so GSAP interpolates instead of snapping.
        # Card CSS parks clip-path:circle(0% at X% Y%) for pre-T frames.
        dur_ib = float(a.get("data-anim-duration", 0.7) or 0.7)
        ox = a.get("data-anim-origin-x", "32")
        oy = a.get("data-anim-origin-y", "38")
        return (f"tl.fromTo('{s}', {{ clipPath: 'circle(0% at {ox}% {oy}%)' }}, "
                f"{{ clipPath: 'circle(150% at {ox}% {oy}%)', duration: {dur_ib}, ease: 'power2.out' }}, {{T}});")
    if kind == "rgb-split":
        # 3-frame RGB-split glitch on the WHOLE card via two tinted clone layers
        # (__ikGlitch; load-time, inherits the card's text automatically).
        # Dark text/flat-color cards only — photos tint wrong.
        return (f"(function(){{var g=__ikGlitch('.card-host[data-card-id=\"{card_id}\"]');if(!g)return;"
                f"tl.set(g.a,{{opacity:0.85,x:-4}},{{T}});tl.set(g.b,{{opacity:0.85,x:4}},{{T}});"
                f"tl.set(g.a,{{x:3,y:-2}},{{T}}+0.033);tl.set(g.b,{{x:-3,y:2}},{{T}}+0.033);"
                f"tl.set([g.a,g.b],{{opacity:0,x:0,y:0}},{{T}}+0.1);}})();")
    if kind == "split-flap":
        # airport flap-board: per-char scaleY collapse/expand ×2 with glyph swaps
        # AT THE DIPS (p=0.25 / 0.75). Text swap via the proxy-onUpdate pattern
        # (char-scramble precedent) — NEVER tl.set(textContent), which is not
        # seek-safe. Requires monospace or uniform-width chars (CJK ideal),
        # .char display:inline-block + transform-origin:50% 0. Cap ~14 chars.
        dur_f = float(a.get("data-anim-duration", 0.5) or 0.5)
        stag_f = float(a.get("data-anim-stagger", 0.06) or 0.06)
        d4 = round(dur_f / 4, 4)
        return (f"(function(){{var P='█▓▒░*+=<>#';"
                f"document.querySelectorAll('{s} .char').forEach(function(c,i){{"
                f"var f=c.textContent,seq=[P[(i*7)%P.length],P[(i*7+3)%P.length],f],st={{p:0}};"
                f"c.textContent=seq[0];"
                f"tl.to(st,{{p:1,duration:{dur_f},ease:'none',onUpdate:function(){{"
                f"c.textContent=st.p<0.25?seq[0]:(st.p<0.75?seq[1]:seq[2]);}}}},{{T}}+i*{stag_f});"
                f"tl.to(c,{{keyframes:[{{scaleY:0,duration:{d4}}},{{scaleY:1,duration:{d4}}},"
                f"{{scaleY:0,duration:{d4}}},{{scaleY:1,duration:{d4}}}],ease:'none'}},{{T}}+i*{stag_f});}});}})();")
    if kind == "flip-3d":
        # 90°-swap card flip (NOT preserve-3d — inline filter:blur(0px) from
        # enter gestures flattens 3D descendants and silently breaks two-face
        # flips). Needs .face-front + .face-back children stacked (absolute,
        # inset 0), card CSS parks .face-back{visibility:hidden}. Perspective
        # is set once at load (never animated).
        return (f"(function(){{var el=document.querySelector('{s}');if(!el)return;"
                f"var fr=el.querySelector('.face-front'),bk=el.querySelector('.face-back');if(!fr||!bk)return;"
                f"if(el.parentElement)el.parentElement.style.perspective='1200px';"
                f"tl.fromTo(fr,{{rotationY:0}},{{rotationY:90,duration:0.28,ease:'power2.in'}},{{T}});"
                f"tl.set(fr,{{visibility:'hidden'}},{{T}}+0.28);tl.set(bk,{{visibility:'visible'}},{{T}}+0.28);"
                f"tl.fromTo(bk,{{rotationY:-90}},{{rotationY:0,duration:0.32,ease:'power2.out'}},{{T}}+0.28);}})();")
    # ── previously documented-but-unimplemented kinds (now live; table-compiler parity) ──
    if kind == "blur-in":
        return (f"tl.fromTo('{s}', {{ opacity: 0, filter: 'blur(12px)' }}, "
                f"{{ opacity: 1, filter: 'blur(0px)', duration: {dur}, ease: 'expo.out' }}, {{T}});")
    if kind == "typewriter":
        # per-char fade, linear, slow stagger. Element needs <span class="char"> children.
        return (f"tl.fromTo('{s} .char', {{ opacity: 0 }}, "
                f"{{ opacity: 1, duration: {dur}, ease: 'none', stagger: {stag} }}, {{T}});")
    if kind == "morph-to":
        props = a.get("data-anim-props", "{}")
        return f"tl.to('{s}', Object.assign({{ duration: {dur}, ease: 'expo.out' }}, {props}), {{T}});"
    # 'settle' (default) and anything unknown → the safe settle entrance (spring landing)
    return f"tl.fromTo('{s}', {{ opacity: 0, y: 28, filter: 'blur(6px)' }}, {{ opacity: 1, y: 0, filter: 'blur(0px)', duration: {dur}, ease: 'back.out(1.4)' }}, {{T}});"


# --- timing validation ----------------------------------------------------
MIN_ONSCREEN_SEC = 0.6


def _validate_timing(cards, slip):
    """Warn (stderr, non-fatal) on storyboard timing that will render badly.
    The script now owns timeline emission, so it must surface what a human
    hand-authoring would have noticed: too-short cards, non-monotonic starts,
    and the slip-overlap contract (card[i] enters at ~card[i-1].endSec − slip).
    """
    prev_start = None
    prev_end = None
    prev_cut = False  # previous card's transition == 'cut' → next starts AT the boundary
    prev_soft = False  # shatter/blinds/punch: slip OR hard boundary both read fine
    for i, c in enumerate(cards):
        cid = c.get("id", f"card[{i}]")
        start = float(c["startSec"])
        end = float(c["endSec"])
        if end - start < MIN_ONSCREEN_SEC:
            print(f"build-timeline: WARN {cid} on-screen {end - start:.2f}s < {MIN_ONSCREEN_SEC}s "
                  f"— reads as a flash; merge into a neighbor.", file=sys.stderr)
        if prev_start is not None and start < prev_start:
            print(f"build-timeline: WARN {cid} startSec {start} < previous card's start "
                  f"{prev_start} — cards out of order.", file=sys.stderr)
        if prev_end is not None:
            # A hard cut has no slip overlap: the next card starts at prev.endSec.
            want = round(prev_end, 2) if prev_cut else round(prev_end - slip, 2)
            if prev_soft and (prev_end - slip - 0.12) <= start <= (prev_end + 0.12):
                pass  # impact exits accept either contract — no warning
            elif abs(start - want) > 0.12:
                hint = ("hard-cut contract wants ~{0} (= prev.endSec, no overlap)" if prev_cut
                        else "silky-slip contract wants ~{0} (prev.endSec − SLIP)").format(want)
                print(f"build-timeline: WARN {cid} starts at {start} but the {hint}. "
                      f"Transition may read as a cut/gap.", file=sys.stderr)
        prev_start, prev_end = start, end
        # flash-cut is also a hard boundary: next card starts AT prev.endSec.
        tr = (c.get("transition") or "").strip()
        prev_cut = tr in ("cut", "flash-cut")
        prev_soft = tr in ("shatter", "blinds", "punch")


# --- film direction lints (opt-in: storyboard carries a "direction" block) --
def _validate_direction(direction, film_meta):
    """The pr-to-video 'Video direction' doctrine as machine reminders, all
    stderr-only. Opt-in — films without a direction block stay silent (keeps
    old projects byte- AND stderr-stable). Checks: framing rotation (adjacent
    cards moving identically), front-load (all reveals in the first ~30% of a
    long card), breather allocation, and heldCards purity."""
    prev = None
    for m in film_meta:
        sig = (m["beat"], m["shot"], m["zone"])
        if prev is not None and sig == prev["sig"] and m["shot"] is None:
            print(f"build-timeline: WARN direction: {prev['id']} → {m['id']} repeat the same "
                  f"framing (beat={m['beat']} zone={m['zone']}) — rotate the composition "
                  f"(≥3 framings per film, never the same twice in a row).", file=sys.stderr)
        prev = {"sig": sig, "id": m["id"]}
        rels = m["anim_rels"]
        if m["dd"] >= 4 and len(rels) >= 2 and max(rels) < m["dd"] * 0.3 and m["shot"] is None:
            print(f"build-timeline: WARN direction: {m['id']} fires all {len(rels)} reveals in "
                  f"the first 30% of {m['dd']:.1f}s then freezes（前铺后冻）— spread reveals "
                  f"into the back half (data-anim-at-word, or a shot preset).", file=sys.stderr)
    held_ids = set(direction.get("heldCards") or [])
    for m in film_meta:
        if m["id"] in held_ids and (m["impact"] or len(m["anim_rels"]) > 2):
            print(f"build-timeline: WARN direction: {m['id']} is declared a held/breather card "
                  f"but carries impact motion or {len(m['anim_rels'])} anims — a breather "
                  f"holds still.", file=sys.stderr)
    if len(film_meta) >= 5 and not any(
            m["beat"] == "hold" or m["shot"] == "quote-hold" or m["id"] in held_ids
            for m in film_meta):
        print("build-timeline: WARN direction: no breather card in the film — allocate one "
              "hold/quote-hold so the rhythm can breathe (energy needs contrast).", file=sys.stderr)


# --- generation -----------------------------------------------------------
def gen(work, slip):
    sb_path = os.path.join(work, "storyboard.json")
    idx_path = os.path.join(work, "public", "index.html")
    cards_dir = os.path.join(work, "public", "cards")
    for p in (sb_path, idx_path):
        if not os.path.exists(p):
            sys.exit(f"build-timeline: missing {p}")

    sb = json.load(open(sb_path, encoding="utf-8"))
    comp = sb.get("composition", {})
    fps = comp.get("fps", 30)
    W = comp.get("width", 1920)
    H = comp.get("height", 1080)
    comp_dur = comp.get("durationSeconds", 0)
    seed = int(comp.get("seed", 0) or 0)
    bg_cfg = comp.get("background")  # optional {key, accent, opacity}; None = no atmosphere
    # tone-aware flash color: light theme boards get an ink flash (warm white
    # is invisible on paper). composition.flashColor overrides; None (dark /
    # unknown themes) keeps the default and the emitted JS byte-identical.
    LIGHT_THEMES = ("classic", "mint", "craft", "mono")
    flash_color = comp.get("flashColor") or (
        "#1A1814" if comp.get("themeId") in LIGHT_THEMES else None)
    # word-time index (transcript.json is a sibling of storyboard.json) — powers
    # data-anim-at-word, shot slot atWord cues, and string-form videoPunch.
    # Missing transcript → empty index, all word cues warn + fall back.
    words = WordIndex(os.path.join(work, "transcript.json"))
    cards = sb.get("cards", [])
    if not cards:
        sys.exit("build-timeline: storyboard has no cards")

    _validate_timing(cards, slip)

    hosts = []
    tl_lines = []
    film_meta = []          # per-card digest for the direction lints (opt-in)
    impact_used = False
    impact_anims = 0        # shake / word-slam data-anims (impact family)
    impact_transitions = 0  # shatter / flash-cut / punch exits (impact family)
    for i, c in enumerate(cards):
        cid = c["id"]
        start = float(c["startSec"])
        end = float(c["endSec"])
        zone = c.get("zone", "fullscreen")
        track = 2 + i
        x, y, w, h = zone_bounds(zone, W, H)
        ds = q(start, fps)
        dd = q(end - start, fps)

        # --- card-host div, with the card fragment inlined -------------------
        frag_path = os.path.join(cards_dir, f"{cid}.html")
        frag = open(frag_path, encoding="utf-8").read().strip() if os.path.exists(frag_path) else f"<!-- {cid}.html not found -->"
        hosts.append(
            f'<div class="card-host clip" data-card-id="{cid}" '
            f'data-start="{ds:.4f}" data-duration="{dd:.4f}" data-track-index="{track}" '
            f'style="left:{fnum(x)}px;top:{fnum(y)}px;width:{fnum(w)}px;height:{fnum(h)}px;visibility:hidden;opacity:0;">\n'
            f"{frag}\n</div>"
        )

        # --- lifecycle -------------------------------------------------------
        exit_t = q(end - slip, fps)
        beat = (c.get("beat") or "settle").strip() or "settle"
        transition = (c.get("transition") or "").strip()
        shot_cfg = c.get("shot")
        shot_tag = f" shot={shot_cfg.get('key')}" if isinstance(shot_cfg, dict) else ""
        tl_lines.append(
            f"    // ── {cid} [{ds:.4f} … {q(end,fps):.4f}] zone={zone} track={track} "
            f"beat={beat}{shot_tag} transition={transition or 'slip'} ──")
        # optional video reframe at this card's slip point (dynamic rhythm opt-in)
        vb = c.get("videoBounds")
        if vb:
            vclass = c.get("videoClass", "video-wrapper framed")
            tl_lines.append(
                f"    tl.set('#video-wrap', {{ className: '{vclass}' }}, {ds:.4f});")
            tl_lines.append(
                f"    tl.to('#video-wrap', {{ left: {fnum(vb['left'])}, top: {fnum(vb['top'])}, "
                f"width: {fnum(vb['width'])}, height: {fnum(vb['height'])}, duration: 0.7, ease: 'power3.inOut' }}, {ds:.4f});")
        # optional speaker punch-in(s): editor-style hard push on #video-wrap at
        # an emphasis moment. videoPunch = seconds relative to card start (number
        # or list). Scale-only — coexists with videoBounds (disjoint props).
        vp = c.get("videoPunch")
        if vp is not None:
            vp_list = vp if isinstance(vp, list) else [vp]
            prev_punch = None
            for t_rel in vp_list:
                # string entry = a spoken phrase → punch lands the moment the
                # speaker says it (resolved from transcript.json word timings).
                if isinstance(t_rel, str):
                    hit = words.resolve(t_rel, start, end)
                    if hit is None:
                        print(f'build-timeline: WARN {cid} videoPunch word "{t_rel}" not found '
                              f"in this card's window — punch skipped.", file=sys.stderr)
                        continue
                    t_abs_p = hit
                else:
                    t_abs_p = start + float(t_rel)
                t0 = q(t_abs_p, fps)
                if prev_punch is not None and t0 - prev_punch < 0.5:
                    print(f"build-timeline: WARN {cid} videoPunch at {t_rel}s is <0.5s after "
                          f"the previous punch — overlapping scale tweens double-render.", file=sys.stderr)
                prev_punch = t0
                tl_lines.append(
                    f"    tl.fromTo('#video-wrap', {{ scale: 1 }}, "
                    f"{{ scale: 1.06, duration: 0.14, ease: 'power4.out' }}, {t0:.4f});")
                tl_lines.append(
                    f"    tl.to('#video-wrap', {{ scale: 1, duration: 0.3, ease: 'power2.inOut' }}, {q(t_abs_p + 0.14, fps):.4f});")
        # enter + on-screen life — a SHOT preset (multi-scene choreography from
        # card_shots.py) when declared, else the card's BEAT. A shot failing
        # validation warns and falls back to the beat, never kills the build.
        # Absent both → 'settle' = legacy slip+drift, kept byte-identical.
        shot_lines = None
        if shot_cfg:
            if c.get("beat"):
                print(f"build-timeline: WARN {cid} declares both beat={beat} and "
                      f"shot={shot_cfg.get('key')} — the shot takes over enter/life.",
                      file=sys.stderr)
            ctx = {"cid": cid, "start": start, "end": end, "ds": ds, "dd": dd,
                   "fps": fps, "comp_dur": comp_dur, "q": q, "words": words,
                   "warn": lambda m: print(f"build-timeline: WARN {m}", file=sys.stderr)}
            shot_lines = emit_shot(shot_cfg, ctx)
        if shot_lines is not None:
            tl_lines.extend(shot_lines)
        else:
            tl_lines.extend(emit_enter_drift(beat, cid, seed, i, ds, comp_dur))
        # internal anims (compiled from the card's data-anim attributes)
        card_anim_rels = []       # relative fire times, for the direction lints
        card_impact_anim = False  # any shake / word-slam on this card
        for a in extract_anims(frag):
            at = float(a.get("data-anim-at", 0.3) or 0.3)
            dur = float(a.get("data-anim-duration", 0.5) or 0.5)
            kind = a.get("data-anim", "settle")
            # data-anim-at-word="短语" → fire when the speaker SAYS it (word-level
            # transcript timing; the precision pr-to-video can only estimate).
            # Optional data-anim-at-word-offset shifts it (e.g. -0.15 anticipation).
            at_word = a.get("data-anim-at-word")
            if at_word and kind != "drift":
                hit = words.resolve(at_word, start - 0.5, end)
                if hit is None:
                    print(f'build-timeline: WARN {cid} #{a.get("id")} at-word "{at_word}" not '
                          f"found in this card's window — falling back to data-anim-at.",
                          file=sys.stderr)
                else:
                    off = float(a.get("data-anim-at-word-offset", 0) or 0)
                    at = max(hit + off - start, 0.05)
            if kind == "rgb-split":
                impact_used = True  # __ikGlitch lives in the shared helpers
            if kind in ("shake", "word-slam"):
                impact_anims += 1
                card_impact_anim = True
            if kind != "drift":
                card_anim_rels.append(at)
            t_abs = q(start, fps) if kind == "drift" else q(start + at, fps)
            stmt = compile_anim(cid, a, fps, comp_dur)
            stmt = stmt.replace("{T_END}", f"{q(start + at + dur, fps):.4f}").replace("{T}", f"{t_abs:.4f}")
            tl_lines.append(f"    {stmt}")
        film_meta.append({"id": cid, "beat": beat, "zone": zone, "dd": dd,
                          "shot": (shot_cfg or {}).get("key") if isinstance(shot_cfg, dict) else None,
                          "anim_rels": card_anim_rels,
                          "impact": (transition in ("shatter", "flash-cut", "punch")
                                     or beat == "slam" or card_impact_anim)})
        # exit — handoff governed by the card's `transition` (now live): cut =
        # hard frame-boundary, wipe = clip sweep, impact kit = shatter / blinds /
        # flash-cut / punch, else silky slip-up + blur.
        tl_lines.extend(emit_exit(transition, cid, exit_t, end, fps,
                                  shard_seed=seed + i * 31 + 7, flash_color=flash_color))
        tl_lines.append("")
        if transition in IMPACT_TRANSITIONS:
            impact_used = True
        if transition in ("shatter", "flash-cut", "punch"):
            impact_transitions += 1
        if transition == "shatter" and end - start < 1.6:
            print(f"build-timeline: WARN {cid} uses shatter but is only {end - start:.2f}s "
                  f"on screen — the shatter eats its last ~1s; give it ≥1.6s.", file=sys.stderr)
        if beat == "slam" and end - start < 2.5:
            print(f"build-timeline: WARN {cid} uses beat=slam but is only {end - start:.2f}s "
                  f"on screen — the staggered slam entry (0.3s/child) eats most of it; "
                  f"give it ≥2.5s or fewer children.", file=sys.stderr)

    # film direction lints — only when the storyboard opts in with a direction
    # block (keeps old projects' stderr identical).
    if isinstance(sb.get("direction"), dict):
        _validate_direction(sb["direction"], film_meta)

    # whole-film impact budget（炸裂，但克制）: policy is ≤3 impact-family uses
    # (shatter/flash-cut/punch exits + shake/word-slam anims + slam beats).
    impact_total = impact_transitions + impact_anims + sum(
        1 for c in cards if (c.get("beat") or "").strip() == "slam")
    if impact_total > 3:
        print(f"build-timeline: WARN {impact_total} impact-family uses across the film "
              f"(budget ≤3) — a film that slams every card doesn't 炸, it 吵. "
              f"Keep the strongest 3, demote the rest to the silky kit.", file=sys.stderr)

    # impact-kit helpers — prepended once, before the first per-card use.
    if impact_used:
        tl_lines = [IMPACT_HELPERS] + tl_lines

    # optional background atmosphere — prepend the draw(t) hook to the timeline
    # and inject the <canvas> + script tags at the background marker.
    bg_block = None
    if bg_cfg:
        bkey = bg_cfg.get("key", "dark-particles")
        bacc = bg_cfg.get("accent", "#7aa2ff")
        bopa = bg_cfg.get("opacity", 1)
        tl_lines = [
            "    // ── background atmosphere — Backgrounds.make → draw(t) on master tl ──",
            "    (function(){ var cv=document.getElementById('bg-atmo');",
            "      if(!cv||typeof Backgrounds==='undefined')return;",
            f"      var __bg=Backgrounds.make('{bkey}', cv, {{ accent:'{bacc}', opacity:{bopa} }});",
            "      var __bc={t:0};",
            "      tl.to(__bc,{t:compDurationSec,duration:compDurationSec,ease:'none',"
            "onUpdate:function(){__bg.draw(__bc.t);}},0);",
            "      __bg.draw(0); })();",
            "",
        ] + tl_lines
        bg_block = (f"{BG_BEGIN}\n"
                    f'  <canvas id="bg-atmo" width="{W}" height="{H}" '
                    f'style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;"></canvas>\n'
                    f'  <script src="vendor/curve-atmosphere.js"></script>\n'
                    f'  <script src="vendor/backgrounds.js"></script>\n'
                    f"  {BG_END}")

    hosts_block = f"{HOSTS_BEGIN}\n" + "\n".join(hosts) + f"\n  {HOSTS_END}"
    tl_block = f"{TL_BEGIN}\n" + "\n".join(tl_lines) + f"\n    {TL_END}"

    html = open(idx_path, encoding="utf-8").read()
    html = _inject(html, HOSTS_MARKER, HOSTS_BEGIN, HOSTS_END, hosts_block)
    html = _inject(html, TL_MARKER, TL_BEGIN, TL_END, tl_block)
    if bg_block:
        html = _inject(html, BG_MARKER, BG_BEGIN, BG_END, bg_block)
    open(idx_path, "w", encoding="utf-8").write(html)
    print(f"build-timeline: wrote {len(cards)} cards"
          + (f" + bg={bg_cfg.get('key')}" if bg_cfg else "") + f" → {idx_path}")


def _inject(html, marker, begin, end, block):
    """Replace a previously-generated region (begin…end) if present, else the marker."""
    pat = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.DOTALL)
    if pat.search(html):
        return pat.sub(lambda _: block, html)
    if marker in html:
        return html.replace(marker, block, 1)
    sys.exit(f"build-timeline: neither marker '{marker}' nor a prior generated block found in index.html")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="work dir containing storyboard.json + public/")
    ap.add_argument("--slip", type=float, default=SLIP_DEFAULT)
    args = ap.parse_args()
    gen(args.work, args.slip)
