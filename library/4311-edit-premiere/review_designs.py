#!/usr/bin/env python3
"""
review_designs.py — vision overlap-review loop for the design diagrams (hyperframes + claude).

  python3 review_designs.py BROLL_DIR      (needs ANTHROPIC_API_KEY; DESIGN_REVIEW_MAX env, default 3)

Runs AFTER render_designs.py. For each design it extracts the FINAL frame of the rendered .mp4 (the
fully built-up state) and asks the vision model whether any elements OVERLAP/occlude each other or get
CLIPPED at the frame edge. If so, it re-authors the design's HTML (vision fix, given the frame + the
current HTML + the issues), re-wraps + re-renders just that one design (render_designs.render_one), and
re-checks — up to DESIGN_REVIEW_MAX passes. Only FAILING designs re-render, so clean ones cost one
frame-extract + one vision call. Keeps the last version regardless (overlap is cosmetic) and logs the
verdict to broll/design_review.json. Degrades gracefully: no ANTHROPIC_API_KEY -> writes {} and exits 0.
"""
import sys, os, json, re, base64, subprocess, tempfile
import lf_trace  # noqa: F401  opt-in Langfuse tracing (no-op unless configured)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from plan_broll import call_json, SCHEMA_DESIGN, wrap
from render_designs import render_one


def sanitize_css(css):
    """Drop any html/body/* BACKGROUND the re-author added. The page TEMPLATE owns the body background:
    its `/*BG*/background: transparent;` sentinel stays transparent for the .mov (alpha overlay) and is
    swapped to a dark gradient for the opaque .mp4 preview. A re-authored `html,body{background:...}`
    rule (no sentinel) overrides it and renders the .mp4 with a blank/white body — so strip it and let
    the template win (deterministic; the prompt also forbids it)."""
    def repl(m):
        sel, body = m.group(1), m.group(2)
        if re.search(r"(^|,)\s*(html|body|\*)\s*(,|$)", sel.strip(), re.I):
            body = re.sub(r"background(-color|-image)?\s*:[^;}]*;?", "", body, flags=re.I)
        return f"{sel}{{{body}}}"
    return re.sub(r"([^{}]+)\{([^{}]*)\}", repl, css)

CHECK_SYS = """You are a strict LAYOUT QA gate for an animated design diagram — a 1080x960 b-roll overlay
(later composited into the centre of a vertical reel). You are given its FINAL frame (the fully built-up
end state), which IS the 1080x960 canvas. Return ok=false and list concrete `issues` ONLY for real
layout faults:
- elements OVERLAPPING / colliding so text or content is occluded or hard to read (text on top of text,
  a box covering a label, shapes mashed together);
- any text or element CLIPPED / cut off at an edge of this 1080x960 frame (it overflowed the canvas).
Intentional, tasteful layering is fine (a label inside a card, an icon in a button, a caption on a
panel) — do NOT flag those. ok=true with empty issues if the layout is clean, readable, and nothing is
cut off. Be specific in each issue (which elements, where)."""

CHECK_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean", "description": "true if nothing overlaps illegibly or is clipped"},
        "issues": {"type": "array", "items": {"type": "string"},
                   "description": "concrete overlap/occlusion/edge-clip problems; empty if clean"},
    }, "required": ["ok", "issues"],
}

FIX_SYS = """You fix ONLY the LAYOUT of an animated HTML/CSS/GSAP design (a 1080x960 b-roll graphic
animated with a paused GSAP timeline `tl`). You are given the FINAL rendered frame, the current page
HTML, and the layout issues. Return corrected `css`, `root_html`, `timeline_js` that resolve the issues
by changing GEOMETRY ONLY — position, size, spacing, line-wrapping, font-size, alignment — so nothing
overlaps illegibly and nothing is clipped. Your design CANVAS is 1080x960 (the whole frame you render,
later centred in the reel); keep ALL content within the 1080x960 canvas and do not overflow it (anything
outside is cut). Use the full width + height (~80px margins).

HARD CONSTRAINTS — change NOTHING else:
- Keep the page background TRANSPARENT. Do NOT set a background color/image on html, body, #root, or any
  full-bleed wrapper, and do NOT add an opaque full-frame layer. The design composites over video (its
  .mov must stay transparent); a dark backdrop is added separately for the opaque preview. (If the design
  is dark-themed with light text, that's because the backdrop is dark — do not "fix" it by adding a light
  background.)
- Preserve EVERY text string verbatim and its existing color / font / weight. Do not drop, add, rename,
  recolor, or restyle any text or element — only MOVE / RESIZE to de-overlap.
- Keep the same animation (timeline_js); only adjust the target geometry you moved. No infinite loops.
You return ONLY the three parts (css = contents of the <style>, root_html = inner HTML of #root,
timeline_js = the GSAP timeline code); page boilerplate is re-added automatically — no <html>/<head>/
<script> scaffolding."""

# Same job, but for the "classic" == "jakebeau_" brand style: the design is LIGHT on purpose — a solid
# white #sheet, black ink, grey metadata, stark inverted black panels, and at most ONE rationed #0000EE
# link accent. The default FIX_SYS above tells the model to keep things transparent and never add a
# light background, which would DESTROY this design; this variant preserves the white sheet + brand
# palette and fixes geometry only.
FIX_SYS_CLASSIC = """You fix ONLY the LAYOUT of a minimal, editorial HTML/CSS/GSAP design (a 1080x960
b-roll graphic in the "jakebeau_" brand — JJJJound x classic-HTML: a SOLID WHITE SHEET, black ink, grey
metadata, stark inverted BLACK panels, and at most ONE rationed classic-web link-blue #0000EE accent;
animated with a paused GSAP timeline `tl`). You are given the FINAL rendered frame, the current page
HTML, and the layout issues. Return corrected `css`, `root_html`, `timeline_js` that resolve the issues
by changing GEOMETRY ONLY — position, size, spacing, line-wrapping, font-size, alignment — so nothing
overlaps illegibly and nothing is clipped. Your CANVAS is 1080x960 (the whole frame, later centred in
the reel); keep ALL content within it (~90px margins) and do not overflow.

HARD CONSTRAINTS — change NOTHING else:
- KEEP THE WHITE SHEET. A `#sheet` element (position:absolute; inset:0; background:#FFFFFF;) must remain
  the FIRST child so the design reads as one solid white card. This design is LIGHT ON PURPOSE — do NOT
  remove or hide the white sheet, do NOT make it transparent, and do NOT switch to a dark theme. (Do not
  set a background on html/body; the white #sheet is the surface.)
- PRESERVE THE PALETTE EXACTLY: paper #FFFFFF, ink #000000, body #0A0A0A, stone #8C8C8C, rule #E5E5E5,
  and at most ONE #0000EE accent — no other colors, NO color fills, no gradients, no shadows, sharp
  square corners; black inverted panels are the brand's "bold". Preserve every text string verbatim and
  its existing color / font / weight. Do not drop, add, rename, recolor, or restyle any text or element
  — only MOVE / RESIZE to de-overlap.
- Keep the same animation (timeline_js); only adjust the geometry you moved. No infinite loops.
You return ONLY the three parts (css, root_html, timeline_js); page boilerplate is re-added
automatically — no <html>/<head>/<script> scaffolding."""


def last_frame(mp4, png):
    """Grab the final frame (~0.3s before end = fully built-up) of the design .mp4 to a PNG."""
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.3", "-i", mp4,
                        "-frames:v", "1", "-update", "1", png],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return os.path.isfile(png) and os.path.getsize(png) > 0
    except subprocess.CalledProcessError:
        return False


def _img(png):
    data = base64.standard_b64encode(open(png, "rb").read()).decode()
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}}


def review_one(client, dz, broll_dir, max_passes):
    fix_sys = FIX_SYS_CLASSIC if dz.get("style") == "classic" else FIX_SYS   # keep the white sheet, not transparency
    label = os.path.splitext(os.path.basename(dz.get("html", "?")))[0]
    mp4 = os.path.join(broll_dir, dz.get("mp4", ""))
    html_path = os.path.join(broll_dir, dz.get("html", ""))
    if not os.path.isfile(mp4) or not os.path.isfile(html_path):
        return {"id": dz.get("id"), "label": label, "skipped": "missing mp4/html"}
    concept = dz.get("concept", "")
    fd, png = tempfile.mkstemp(suffix=".png"); os.close(fd)
    passes, fixes, issues, final_ok = 0, 0, [], False
    try:
        for p in range(max_passes):
            passes = p + 1
            if not last_frame(mp4, png):
                issues = ["frame-extract-failed"]; final_ok = True; break
            try:
                v = call_json(client, CHECK_SYS, CHECK_SCHEMA, [
                    {"type": "text", "text": f'Final frame of an animated design diagram '
                     f'(1080x1920 vertical b-roll). Concept: "{concept}".'},
                    _img(png),
                    {"type": "text", "text": "Do any elements overlap/occlude each other illegibly, or "
                     "get clipped at the frame edge? List concrete issues."}])
            except Exception as e:
                issues = [f"check-error:{type(e).__name__}"]; final_ok = True; break   # don't churn on API error
            issues = v.get("issues", []) or []
            if v.get("ok"):
                final_ok = True; break
            if p == max_passes - 1:
                break                                          # out of passes -> keep last, log issues
            try:                                               # vision fix -> corrected parts
                parts = call_json(client, fix_sys, SCHEMA_DESIGN, [
                    {"type": "text", "text": "Final rendered frame (the layout problems are visible here):"},
                    _img(png),
                    {"type": "text", "text": "Current page HTML (return corrected css / root_html / "
                     "timeline_js only):\n\n" + open(html_path).read()},
                    {"type": "text", "text": "Layout issues to FIX:\n- " + "\n- ".join(issues)}],
                    max_tokens=12000)
            except Exception as e:
                issues = issues + [f"fix-error:{type(e).__name__}"]; break
            parts["css"] = sanitize_css(parts.get("css", ""))      # keep the template's body bg (see above)
            open(html_path, "w").write(wrap(parts, dz.get("dur_s", 5)))
            _, ok, info = render_one(dz, broll_dir)
            fixes += 1
            if not ok:
                issues = issues + [f"re-render-failed:{info}"]; break
        return {"id": dz.get("id"), "label": label, "kind": dz.get("kind"), "mode": dz.get("mode"),
                "passes": passes, "fixes": fixes, "final_ok": final_ok, "issues": issues}
    finally:
        try:
            os.remove(png)
        except OSError:
            pass


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    broll_dir = sys.argv[1].rstrip("/")
    out_path = os.path.join(broll_dir, "design_review.json")
    max_passes = max(1, int(os.environ.get("DESIGN_REVIEW_MAX", "3")))
    plan_path = os.path.join(broll_dir, "broll_plan.json")

    def write(d, msg):
        tmp = out_path + ".tmp"
        json.dump(d, open(tmp, "w"), indent=1)
        os.replace(tmp, out_path)
        print(msg)

    if not os.path.isfile(plan_path):
        print("no broll_plan.json; nothing to do"); return
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return write({}, "no ANTHROPIC_API_KEY -> skipped design review (designs unchanged)")
    import anthropic
    client = anthropic.Anthropic()

    designs = json.load(open(plan_path)).get("designs", [])
    report = {}
    for dz in designs:
        r = review_one(client, dz, broll_dir, max_passes)
        report[str(dz.get("id"))] = r
        if r.get("skipped"):
            print(f"  d{(dz.get('id') or 0):02} {r['label']}: skipped ({r['skipped']})")
            continue
        tag = ("CLEAN" if r["final_ok"] and r["fixes"] == 0
               else "FIXED" if r["final_ok"] else "UNRESOLVED")
        print(f"  d{(dz.get('id') or 0):02} {r['label']} [{r.get('kind')}/{r.get('mode')}]: {tag} "
              f"passes={r['passes']} fixes={r['fixes']}  {('; '.join(r['issues']))[:70]}")
    done = [r for r in report.values() if not r.get("skipped")]
    clean = sum(1 for r in done if r["final_ok"] and r["fixes"] == 0)
    fixed = sum(1 for r in done if r["final_ok"] and r["fixes"] > 0)
    unresolved = sum(1 for r in done if not r["final_ok"])
    write(report, f"design review: {len(done)} designs — {clean} clean, {fixed} fixed, "
                  f"{unresolved} unresolved -> {out_path}")


if __name__ == "__main__":
    main()
