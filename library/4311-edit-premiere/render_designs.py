#!/usr/bin/env python3
"""
render_designs.py — Stage 5d. Render each beat's design HTML to b-roll video with HyperFrames:
a TRANSPARENT ProRes 4444 .mov (alpha overlay) AND an OPAQUE .mp4 (full-frame), into
BROLL_DIR/designs/seg##-{hf,claude}.{mov,mp4}.

  /usr/bin/python3 render_designs.py BROLL_DIR

Reads broll_plan.json. The HTML (from plan_broll.py) is authored transparent; for the opaque
pass we swap the /*BG*/ sentinel to a dark background before rendering. Uses `npx hyperframes`
(Node >=22 + ffmpeg, both verified present). One hf project is created once in BROLL_DIR/hf and
each composition is rendered via `-c`. `--format mov` = transparent prores (yuva), mp4 = opaque.

`render_one(dz, broll_dir)` is module-level + standalone (does NOT clear designs/), so the overlap
review (review_designs.py) can re-render a single design after re-authoring its HTML.
"""
import sys, os, json, shutil, glob, subprocess, re
from concurrent.futures import ThreadPoolExecutor

# The transparent .mov must NOT carry an opaque full-frame card, or it looks identical to the opaque
# .mp4. Classic/brand designs draw their own white #sheet (background:#FFFFFF, inset:0) — for the .mov
# pass we null that one sheet background to transparent so only the diagram ELEMENTS composite over the
# speaker. Default designs have no opaque sheet, so this is a no-op there.
_SHEET_BG_RE = re.compile(r'(#sheet\s*\{[^}]*?background\s*:\s*)[^;}]+', re.I)


def transparent_sheet(html):
    return _SHEET_BG_RE.sub(r'\1transparent', html, count=1)


def dark_mode(html):
    """A 'dark mode' transparent variant: assumes a DARKER background behind the overlay, so it
    lightens the elements. Drops the opaque sheet, then swaps the brand ink<->paper (so black text +
    inverted black panels become white, white panel-text becomes black) and lightens the near-black
    body + the blue accent for legibility on dark footage. Brand designs use uppercase 6-digit hex."""
    h = transparent_sheet(html)
    h = (h.replace("#000000", "@@INK@@").replace("#FFFFFF", "#000000").replace("@@INK@@", "#FFFFFF")
           .replace("#0A0A0A", "#F2F2F2")        # near-black body copy -> near-white
           .replace("#0000EE", "#5B8CFF")        # link blue -> lighter blue for a dark ground
           .replace("#9A9A9A", "#C2C2C2"))       # footer grey -> lighter
    return h

FPS = "24"
# Opaque .mp4 pass background, per design STYLE (plan_broll stamps dz["style"]). "default" = the dark
# keynote gradient (light elements read over it); "classic" = white (the design already draws its own
# white #sheet, so this just keeps the margins clean).
OPAQUE_BG = {
    "default": "radial-gradient(circle at 50% 32%, #1b1f33 0%, #0a0b12 70%)",
    "classic": "#ffffff",
}
SENTINEL = "/*BG*/background: transparent;"


def opaque_bg_for(dz):
    return OPAQUE_BG.get((dz or {}).get("style", "default"), OPAQUE_BG["default"])


def find_npx():
    npx = shutil.which("npx")
    if npx:
        return npx
    cands = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/npx")))
    if not cands:
        sys.exit("npx not found (need Node >=22; install nvm/node).")
    return cands[-1]


def _env_for(npx):
    return dict(os.environ, PATH=os.path.dirname(npx) + os.pathsep + os.environ.get("PATH", ""))


def ensure_hf(broll_dir, npx, env):
    """The one hyperframes project dir (BROLL_DIR/hf), created once. Idempotent."""
    hf = os.path.join(broll_dir, "hf")
    if not os.path.isfile(os.path.join(hf, "hyperframes.json")):
        print("init hyperframes project...")
        subprocess.run([npx, "-y", "hyperframes", "init", "hf", "-e", "blank",
                        "--non-interactive", "--skip-skills", "--skip-transcribe",
                        "--resolution", "portrait"],
                       cwd=broll_dir, env=env, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return hf


def render(comp_name, out_path, fmt, hf, env):
    subprocess.run([_NPX(env), "-y", "hyperframes", "render",
                    "-c", comp_name, "-o", out_path, "--format", fmt, "--fps", FPS,
                    "--workers", "1", "--quiet"],
                   cwd=hf, env=env, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _NPX(env):
    """npx path consistent with `env`'s PATH (so render() doesn't re-probe)."""
    for d in env.get("PATH", "").split(os.pathsep):
        c = os.path.join(d, "npx")
        if os.path.isfile(c):
            return c
    return find_npx()


def pixfmt(path):
    try:
        return subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=pix_fmt", "-of", "default=nw=1:nk=1", path]
        ).decode().strip()
    except Exception:
        return "?"


def pad_tail(path, fmt, secs=0.5):
    """Clone-extend the last frame by `secs` so the file is comfortably >= its timeline slot.
    hyperframes renders to dur_s seconds, which can round a frame under the slot; place_broll.py
    then trims this padded clip back to the EXACT slot length, so designs fill their slot with no
    trailing gap. Re-encodes (prores 4444 keeps alpha for .mov; h264 for .mp4)."""
    if not os.path.isfile(path):
        return
    base, ext = os.path.splitext(path)
    tmp = base + ".pad" + ext
    codec = (["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
             if fmt == "mov" else ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"])
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path,
                        "-vf", f"tpad=stop_mode=clone:stop_duration={secs}", "-r", FPS, *codec, tmp],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.replace(tmp, path)
    except subprocess.CalledProcessError:
        if os.path.isfile(tmp):
            os.remove(tmp)


def render_one(dz, broll_dir, hf=None, npx=None, env=None):
    """Render one design's transparent .mov + opaque .mp4 (does NOT clear designs/, so it's safe to
    re-render a single design). Per-job temp comp files so concurrent renders don't clobber each other.
    npx/env/hf are computed if not passed (so review_designs can call render_one(dz, broll_dir) directly)."""
    if npx is None:
        npx = find_npx()
    if env is None:
        env = _env_for(npx)
    if hf is None:
        hf = ensure_hf(broll_dir, npx, env)
    label = os.path.splitext(os.path.basename(dz["html"]))[0]
    src = os.path.join(broll_dir, dz["html"])
    if not os.path.isfile(src):
        return (label, False, "missing html")
    cur, curop = f"_cur_{label}.html", f"_curop_{label}.html"
    raw = open(src).read()
    # .mov = transparent overlay (drop any opaque full-frame sheet); .mp4 = opaque (swap page bg)
    open(os.path.join(hf, cur), "w").write(transparent_sheet(raw))
    open(os.path.join(hf, curop), "w").write(
        raw.replace(SENTINEL, f"/*BG*/background: {opaque_bg_for(dz)};"))
    try:
        render(cur, os.path.join(broll_dir, dz["mov"]), "mov", hf, env)
        pad_tail(os.path.join(broll_dir, dz["mov"]), "mov")
        render(curop, os.path.join(broll_dir, dz["mp4"]), "mp4", hf, env)
        pad_tail(os.path.join(broll_dir, dz["mp4"]), "mp4")
        return (label, True, f"{dz['dur_s']}s mov({pixfmt(os.path.join(broll_dir, dz['mov']))}) + mp4")
    except subprocess.CalledProcessError as e:
        return (label, False, f"render failed: {e}")
    finally:
        for t in (cur, curop):
            try:
                os.remove(os.path.join(hf, t))
            except OSError:
                pass


def main():
    broll_dir = sys.argv[1]
    plan = json.load(open(os.path.join(broll_dir, "broll_plan.json")))
    designs = os.path.join(broll_dir, "designs")
    shutil.rmtree(designs, ignore_errors=True); os.makedirs(designs, exist_ok=True)  # fresh each run
    npx = find_npx()
    env = _env_for(npx)
    hf = ensure_hf(broll_dir, npx, env)

    designs_list = plan.get("designs", [])
    ok = bad = 0
    with ThreadPoolExecutor(max_workers=4) as ex:          # ~4 concurrent renders
        for label, success, info in ex.map(lambda dz: render_one(dz, broll_dir, hf, npx, env), designs_list):
            print(f"  [{label}] {info}")
            ok, bad = (ok + 1, bad) if success else (ok, bad + 1)
    print(f"designs: {ok} rendered, {bad} failed -> {designs}")


if __name__ == "__main__":
    main()
