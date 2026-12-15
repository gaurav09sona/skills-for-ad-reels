"""v2.1 phase 12 checks: vedit's own renderer runs HyperFrames registry blocks. Run from the skill root:

    scripts/.venv/Scripts/python.exe tests/test_phase12.py [--render] [--cli]

The default run is light: the runtime shim's syntax and contract, the compatibility list and the feature scan, the
self-contained page (the block inlined), the font faces taken from HyperFrames' own cache, placing a block on the
html engine from an already-fetched project, the Studio wiring and the renderer's hand-over of animation clocks.
--render (Chrome) runs a synthetic composition through the shim and checks by pixel: clip windows, each
composition's own clock, variables (defaults, mount values, CSS var), slots and the end of a mount. --cli also
renders five registry blocks both ways (vedit's renderer and the HyperFrames CLI `snapshot`) and compares them by
SSIM (it fetches the blocks with the CLI: network).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["VEDIT_PERSONAL_DIR"] = str(ROOT / "tests" / "out" / "personal_test")

from PIL import Image  # noqa: E402

from vedit import hf, mg  # noqa: E402
from vedit.media import ffmpeg  # noqa: E402
from vedit.timeline import Clip  # noqa: E402

OUT = (ROOT / "tests" / "out" / "p12").resolve()
RENDER = "--render" in sys.argv or "--cli" in sys.argv
CLI = "--cli" in sys.argv
REGISTRY = Path(os.environ.get("HF_REGISTRY", r"C:\Workspace\Projects\Public\hyperframes\registry"))
VERIFY = ["ai-answer-rank", "bar-chart-race", "code-highlight", "camera-dolly-zoom", "chromatic-radial-split"]
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""), flush=True)


def ff(*args: str) -> None:
    p = subprocess.run([ffmpeg(), "-v", "error", "-y", *args], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-800:])


def project(name: str, size: str = "540x960", dur: float = 6.0):
    from vedit.project import find, init
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    clip = d / "clip.mp4"
    ff("-f", "lavfi", "-i", f"color=c=gray:s={size}:r=30:d={dur}", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
       "-t", str(dur), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(clip))
    w, h = (int(v) for v in size.split("x"))
    p = init(clip, ratio="9:16" if h > w else "16:9", force=True)
    e = p.edit()
    sid = next(iter(e.sources))
    e.main = [Clip(id="a", source=sid, src_in=0.0, src_out=e.sources[sid].duration)]
    p.save_edit(e.layout())
    return find(clip.parent / "edit")


def t_shim() -> None:
    js = ROOT / "mg" / "lib" / "hf-runtime.js"
    ok = subprocess.run(["node", "--check", str(js)], capture_output=True).returncode == 0
    src = js.read_text(encoding="utf-8")
    need = ["data-composition-src", "data-hf-inline", "data-variable-values", "getVariables", "__hfVariables", "data-var-text",
            "data-var-src", "data-slot", "hf-seek", "buildReady", "data-media-start", "data-playback-rate", "__hfOwnsAnimations",
            "__ready", "__seek", "__duration"]
    missing = [k for k in need if k not in src]
    check("the shim compiles and covers the composition contract (mounts, variables, slots, clips, media, clocks)",
          ok and not missing, f"missing: {missing}" if missing else f"{len(src)} bytes")
    r = (ROOT / "mg" / "renderer" / "render.mjs").read_text(encoding="utf-8")
    check("the renderer leaves a page's own animation clocks alone and still lints the shim's timelines",
          "if (!window.__hfOwnsAnimations)" in r and "window.__hfTimelines" in r)


def t_compat() -> None:
    data = json.loads(hf.COMPAT.read_text(encoding="utf-8"))
    items = data["items"]
    html = [k for k, v in items.items() if v["engine"] == "html"]
    check("the compatibility list covers all 210 blocks; most run in vedit's renderer", len(items) == 210 and len(html) >= 170,
          f"{len(html)} html, {len(items) - len(html)} cli")
    reasons = {k: v.get("why", []) for k, v in items.items()}
    lottie = [k for k, w in reasons.items() if any("Lottie" in x for x in w)]
    d3 = [k for k, w in reasons.items() if any("d3" in x for x in w)]
    check("blocks needing the CLI say why (Lottie, d3, three's old global build)", lottie and d3 and all(items[k]["engine"] == "cli" for k in lottie + d3),
          f"lottie {lottie[:2]}, d3 {d3[:2]}")
    gsap = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>'
    cases = {
        "gsap only": (gsap, set(), []),
        "a plugin": ('<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/CustomEase.min.js"></script>', set(), []),
        "d3": ('<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>', set(), ["web script"]),
        "shipped script": ('<script src="lib/shaders.iife.js"></script>', {"lib/shaders.iife.js"}, []),
        "stray script": ('<script src="lib/other.js"></script>', set(), ["local script"]),
        "three map": ('<script type="importmap">{"imports": {"three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}</script>', set(), []),
        "other map": ('<script type="importmap">{"imports": {"x": "https://esm.sh/x"}}</script>', set(), ["import-map"]),
        "lottie": ("<script>window.__hfLottie=[]</script>", set(), ["Lottie"]),
    }
    bad = []
    for label, (h, shipped, want) in cases.items():
        got = hf.features(h, shipped)
        if len(got) != len(want) or any(w not in g for w, g in zip(want, got)):
            bad.append(f"{label}: {got}")
    check("the feature scan: GSAP and plugins, three's module build and shipped scripts run; other web code does not",
          not bad, "; ".join(bad))


def t_page() -> None:
    src = ('<!doctype html><html data-composition-variables=\'[{"id":"t","type":"string","default":"x"}]\'><body>'
           '<div id="b" data-composition-id="b"></div><script>const s = "</script>";</script></body></html>')
    page = hf.page_html(src, "b", {"t": "It's"}, 1080, 1920, 5.0, fonts=[{"family": "Inter", "file": "C:/f.woff2"}],
                        links=["https://fonts.googleapis.com/css2?family=Inter"])
    m = re.search(r'<script type="application/json" id="hf-src">(.*?)</script>', page, re.S)
    back = json.loads(m.group(1)) if m else None
    fit = hf.page_html(src, "b", {}, 1080, 1920, 5.0, native=(1920, 1080))
    check("a block made for another size is scaled to fit and centred, not cropped",
          "transform:scale(0.56250)" in fit and "top:656.25px" in fit and 'data-width="1920"' in fit)
    check("the page inlines the block safely (a '</script' inside survives) and carries fonts, links and variables",
          back == src and '/__mg/hf-runtime.js' in page and 'data-hf-inline="hf-src"' in page and "It&#39;s" in page
          and page.count("</script>") == 5, f"{len(page)} bytes")
    faces = hf.hf_fonts()
    if faces:
        check("font faces come from HyperFrames' own cache (the same files its renderer uses), with their ranges",
              all(Path(f["file"]).exists() for f in faces) and {"Inter"} <= {f["family"] for f in faces}
              and any("range" in f for f in faces), f"{len(faces)} faces: {sorted({f['family'] for f in faces})}")
    else:
        check("no HyperFrames font cache yet: pages fall back to the system fonts", True, "skipped")


def t_place() -> None:
    from vedit import studio
    from vedit.util import short_hash
    name = "camera-dolly-zoom"
    src = REGISTRY / "blocks" / name / f"{name}.html"
    if not src.exists():
        check("placing a block on the html engine (needs the registry checkout)", True, f"skipped: no {src}")
        return
    p = project("place")
    e = p.edit()
    W, H, fps = e.canvas.width, e.canvas.height, e.canvas.fps
    d = float(hf.item(name).get("dur") or 4)
    key = short_hash(hf.HF_VERSION, name, {}, W, H, round(d, 3), fps)
    proj = p.root / "custom" / "hf" / f"{name}_{key[:8]}"
    (proj / "compositions").mkdir(parents=True, exist_ok=True)
    (proj / "hyperframes.json").write_text("{}", encoding="utf-8")       # as if `hyperframes add` had fetched it
    shutil.copy(src, proj / "compositions" / f"{name}.html")
    rep = hf.add(p, name, at=1.0)
    ov = next(o for o in p.edit().overlays if o.id == rep["overlay"])
    page = (p.root / ov.mg.file).read_text(encoding="utf-8")
    check("auto picks vedit's renderer for a compatible block: one self-contained page placed as an MG overlay",
          rep.get("engine") == "html" and ov.mg.engine == "html" and ov.mg.file.endswith("vedit.html")
          and "hf-runtime.js" in page and abs(ov.duration - d) < 1e-6 and "check" not in rep, f"{ov.mg.file}, {ov.duration}s")
    files = studio.app_files()
    live = studio._live_html(p, ov)
    ov2 = ov.model_copy(update={"mg": ov.mg.model_copy(update={"file": "custom/hf/aurora_12345678/vedit.html"})})
    check("the Studio ships the shim and plays a block live, unless its scripts live in the project (then the render)",
          "mg/lib/hf-runtime.js" in files and live and not studio._live_html(p, ov2), f"live {live}")
    st = hf.compat("aurora")
    check("a shader block runs in vedit's renderer from its shipped script, flagged for the Studio",
          st.get("engine") == "html" and st.get("studio") is False, str(st))


SCENE = """<template>
  <style>
    #scene-root { position: absolute; inset: 0; }
    #box { position: absolute; left: 0; top: 80px; width: 40px; height: 40px; background: var(--accent); }
    #flag { position: absolute; left: 360px; top: 0; width: 40px; height: 40px; background: #0000ff; }
    #ok { position: absolute; left: 0; top: 0; width: 20px; height: 20px; background: #ff0000; }
    [data-slot="pic"] { position: absolute; left: 180px; top: 150px; }
  </style>
  <div id="scene-root" data-composition-id="scene"
       data-composition-variables='[{"id":"title","type":"string","default":"Default"},{"id":"accent","type":"color","default":"#ff0000"}]'>
    <div id="ok"></div>
    <div id="title" data-var-text="title" style="position:absolute;left:60px;top:0;color:#fff;font:16px sans-serif">x</div>
    <div id="box"></div>
    <div id="flag" class="clip" data-start="0.5" data-duration="0.5"></div>
    <div data-slot="pic"><div style="width:40px;height:40px;background:#888888"></div></div>
  </div>
  <script>
    const v = window.__hyperframes.getVariables();
    if (v.title === "Hello" && v.accent === "#ff0000") document.getElementById("ok").style.background = "#00ff00";
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#box", { x: 0 }, { x: 200, duration: 1, ease: "none" }, 0);
    window.__timelines["scene"] = tl;
  </script>
</template>"""


def t_runtime() -> None:
    d = OUT / "runtime"
    d.mkdir(parents=True, exist_ok=True)
    src = json.dumps(SCENE).replace("</", "<\\/")
    page = d / "index.html"
    page.write_text(f"""<!doctype html>
<html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#000}}</style>
<script src="/__vendor/gsap.min.js"></script><script src="/__mg/hf-runtime.js"></script></head>
<body>
<div id="main" data-composition-id="main" data-start="0" data-duration="4" data-width="400" data-height="200"
     style="position:relative;width:400px;height:200px">
  <div id="scene" data-composition-id="scene" data-hf-inline="src-scene" data-composition-src="compositions/scene.html"
       data-start="1" data-duration="2" data-variable-values='{{"title":"Hello"}}' style="position:absolute;inset:0">
    <template data-slot="pic"><div style="width:40px;height:40px;background:#00ff00"></div></template>
  </div>
</div>
<script type="application/json" id="src-scene">{src}</script>
</body></html>""", encoding="utf-8")
    shots = {}
    for t in (0.5, 1.5, 2.2, 3.5):
        f = d / f"t{int(t * 10)}.png"
        mg.still(page, f, width=400, height=200, t=t, data={})
        shots[t] = Image.open(f).convert("RGB")
    px = lambda t, xy: shots[t].getpixel(xy)                    # noqa: E731
    red = lambda c: c[0] > 200 and c[1] < 60 and c[2] < 60      # noqa: E731
    blue = lambda c: c[2] > 200 and c[0] < 60                   # noqa: E731
    green = lambda c: c[1] > 200 and c[0] < 60                  # noqa: E731
    dark = lambda c: max(c) < 40                                # noqa: E731
    check("a mount shows only inside its host's window (hidden before 1 s and after 3 s)",
          dark(px(0.5, (20, 100))) and dark(px(3.5, (120, 100))) and dark(px(3.5, (10, 10))),
          f"{px(0.5, (20, 100))} {px(3.5, (120, 100))}")
    check("the scene's timeline runs on its own clock (local 0.5 s: the box half way; local 1.2 s: at the end)",
          red(px(1.5, (120, 100))) and not red(px(1.5, (20, 100))) and red(px(2.2, (220, 100))),
          f"{px(1.5, (120, 100))} {px(2.2, (220, 100))}")
    check("a clip shows only inside [start, start + duration) of its composition's clock",
          blue(px(1.5, (380, 20))) and dark(px(2.2, (380, 20))), f"{px(1.5, (380, 20))} {px(2.2, (380, 20))}")
    check("variables: the mount's value, the declared default and the CSS var all reach the scene",
          green(px(1.5, (10, 10))), str(px(1.5, (10, 10))))
    check("a host's slot template replaces the scene's default slot content", green(px(1.5, (200, 170))),
          str(px(1.5, (200, 170))))


def t_verify() -> None:
    if not hf.exe():
        check("CLI comparison (needs the HyperFrames add-on)", True, "skipped: not installed")
        return
    p = project("verify", size="1080x1080", dur=12.0)
    rep = hf.verify(p, VERIFY)
    for r in rep["items"]:
        check(f"{r['item']}: vedit's renderer matches the HyperFrames CLI (SSIM >= {rep['threshold']})", r["pass"],
              f"SSIM {r['ssim']} at {r['times']}")


def main() -> int:
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    parts = [t_shim, t_compat, t_page, t_place] + ([t_runtime] if RENDER else []) + ([t_verify] if CLI else [])
    for fn in parts:
        try:
            fn()
        except Exception as exc:
            import traceback
            traceback.print_exc()
            check(f"{fn.__name__} ran", False, f"{type(exc).__name__}: {str(exc)[:300]}")
    shutil.rmtree(ROOT / "tests" / "out" / "personal_test", ignore_errors=True)
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
