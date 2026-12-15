"""v2.1 phase 11 checks: the style catalog, footage looks, collage B-roll, kinetic reels, carried transitions, remake
and Moni, vedit's own character. Run from the skill root:

    scripts/.venv/Scripts/python.exe tests/test_phase11.py [--render]

The default run is light (FFmpeg only): the catalog and adopting a look, the eight looks with their grades and
templates, `style apply`, the collage gates and still, the new transitions rendered on two colour clips, a remake plan
and compare, and Moni's rig (mouth shapes, timing, default acting, the loudness envelope, a performance placed on
an edit). --render (Chrome) adds the look templates' runtime lint, the collage assembly stills, the kinetic reel's
lint (WebGL), and Moni's sheet, a transparent sticker, open and shut mouth frames, the lip-sync sheet and the
stage's lint.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["VEDIT_PERSONAL_DIR"] = str(ROOT / "tests" / "out" / "personal_test")

from PIL import Image  # noqa: E402

from vedit import mg, mglint  # noqa: E402
from vedit.media import ffmpeg  # noqa: E402
from vedit.timeline import Canvas, Clip, Edit, Source, Transition  # noqa: E402

OUT = (ROOT / "tests" / "out" / "p11").resolve()
RENDER = "--render" in sys.argv
LOOK_TEMPLATES = ("look_intertitle", "look_ticker", "look_evidence", "look_telestrator", "look_kino_type")
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""), flush=True)


def ff(*args: str) -> None:
    p = subprocess.run([ffmpeg(), "-v", "error", "-y", *args], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-800:])


def colour_clip(path: Path, colour: str, size: str = "270x480", dur: float = 3.0) -> Path:
    ff("-f", "lavfi", "-i", f"color=c={colour}:s={size}:r=30:d={dur}", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
       "-t", str(dur), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path))
    return path


def project(name: str, clip: Path):
    from vedit.project import find, init
    p = init(clip, ratio="9:16", force=True)
    e = p.edit()
    e.main = [Clip(id="a", source=next(iter(e.sources)), src_in=0.0, src_out=e.sources[next(iter(e.sources))].duration)]
    p.save_edit(e.layout())
    return find(clip.parent / "edit")


def t_catalog() -> None:
    from vedit.anim import catalog
    rows = catalog.entries()
    cats = {r.get("category_en") for r in rows}
    big = [r["slug"] for r in rows if not r.get("preview") or Path(r["preview"]).stat().st_size > 90_000]
    check("the catalog holds 66 looks in 11 groups, each with a small preview", len(rows) == 66 and len(cats) == 11 and not big,
          f"{len(rows)} looks, {len(cats)} groups, oversized: {big[:3]}")
    s = catalog.show("watercolor")
    check("a look shows its essence (not the vedit preface)", s["essence"] and "In vedit" not in s["essence"], s["essence"][:70])
    hits = catalog.search(query="newspaper")
    check("the catalog finds looks by words", bool(hits), ", ".join(h["slug"] for h in hits[:5]))
    a = catalog.adopt("risograph", "my-riso")
    d = Path(a["path"])
    check("adopting a look starts a personal style (card, reference, TODO)", (d / "STYLE.md").exists() and
          (d / "references" / "catalog_preview.jpg").exists() and (d / "TODO.md").exists(), str(d))
    lic = (ROOT / "anim" / "catalog" / "CREDITS.md").read_text(encoding="utf-8")
    check("the catalog credits LemoLab (MIT cards, CC BY 4.0 stills)", "CC BY 4.0" in lic and "LemoLab" in lic
          and (ROOT / "anim" / "catalog" / "LICENSE-lemo-opuscar").exists())


def t_looks() -> None:
    from vedit.render import GRADES
    from vedit.styles import load_style
    looks = sorted(f.stem for f in (ROOT / "presets" / "aesthetics").glob("look_*.json"))
    player = (ROOT / "studio" / "js" / "player.js").read_text(encoding="utf-8")
    idx = mg.templates()
    bad = []
    for n in looks:
        st = load_style(n)
        g = st["color"]["preset"]
        if g not in GRADES or not re.search(rf"\b{g}:\s*\{{", player):
            bad.append(f"{n}: grade {g}")
        for tpl in st["graphics"]["templates"]:
            if tpl not in idx:
                bad.append(f"{n}: template {tpl}")
    check("eight footage looks: each grade in the renderer and the Studio, each template shipped", len(looks) == 8 and not bad,
          "; ".join(bad) or ", ".join(looks))
    syn, lint = [], []
    for n in LOOK_TEMPLATES:
        html = mg.template_path(n).read_text(encoding="utf-8")
        for js in re.findall(r"<script>(.*?)</script>", html, re.S):
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(js)
            if subprocess.run(["node", "--check", f.name], capture_output=True).returncode:
                syn.append(n)
            Path(f.name).unlink()
        if mglint.static(mg.template_path(n)):
            lint.append(n)
    check("the five look templates parse and pass the static lint", not syn and not lint, f"{syn} {lint}")
    from vedit.render import render
    src = colour_clip(OUT / "grade_src.mp4", "0xC04020", dur=1.0)
    gray = []
    for g in ("newsreel", "kino", "broadcast", "investigation"):
        e = Edit(name="g", canvas=Canvas(width=270, height=480, fps=30.0),
                 sources={"v": Source(id="v", path=str(src), kind="video", width=270, height=480, duration=1, fps=30, has_audio=True)},
                 main=[Clip(id="c", source="v", src_in=0.0, src_out=1.0)]).layout()
        e.color.preset = g
        out = OUT / f"grade_{g}.mp4"
        render(e, out, work_dir=OUT / f"w_{g}", burn_captions=False)
        png = OUT / f"grade_{g}.png"
        ff("-ss", "0.5", "-i", str(out), "-frames:v", "1", str(png))
        r, gg, b = Image.open(png).convert("RGB").getpixel((135, 240))
        if g in ("newsreel", "kino"):
            gray.append(max(r, gg, b) - min(r, gg, b))
    check("the new grades render; newsreel and kino come out black and white", all(v < 12 for v in gray), f"channel spread {gray}")


def t_style_apply() -> None:
    from vedit.styles import apply_style
    (OUT / "style").mkdir(parents=True, exist_ok=True)
    p = project("style", colour_clip(OUT / "style" / "clip.mp4", "gray"))
    r = apply_style(p, "look_kino_montage")
    e = p.edit()
    check("style apply sets the grade and the caption style and returns the rest as direction",
          e.color.preset == "kino" and e.captions.style == "bold_box" and e.style == "look_kino_montage" and "graphics" in r["direction"],
          f"{e.color.preset}, {e.captions.style}")


def t_collage() -> None:
    from vedit import collage
    d = OUT / "collage"
    d.mkdir(parents=True, exist_ok=True)
    p = project("collage", colour_clip(d / "clip.mp4", "gray", size="540x960", dur=6.0))
    obj = Image.new("RGBA", (400, 600), (0, 0, 0, 0))                     # a photo object that already has alpha
    from PIL import ImageDraw
    dr = ImageDraw.Draw(obj)
    dr.ellipse((60, 40, 340, 320), fill=(180, 150, 120, 255))
    dr.rectangle((110, 300, 290, 600), fill=(60, 80, 140, 255))
    obj.save(d / "object.png")
    r = collage.brief(p, "c1", "Editing used to take a week; now it takes an afternoon.", at=0.5, dur=4)
    b = json.loads(Path(r["brief"]).read_text(encoding="utf-8"))
    b.update({"meaning": "time collapsed", "emotion": "relief", "proposition": "a week folds into an afternoon",
              "objects": [{"name": "editor", "kind": "photo", "source": str(d / "object.png")},
                          {"name": "week", "kind": "paper", "color": "cream", "text": "7 days"},
                          {"name": "afternoon", "kind": "paper", "color": "yellow", "text": "4 hours"}],
              "ground": "blue", "accent": "yellow", "order": ["week", "editor", "afternoon"]})
    Path(r["brief"]).write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    gates = []
    for fn in (lambda: collage.still(p, "c1"),):
        try:
            fn()
            gates.append(False)
        except Exception:
            gates.append(True)
    collage.approve(p, "c1", "metaphor")
    s = collage.still(p, "c1")
    try:
        collage.animate(p, "c1")
        gates.append(False)
    except Exception:
        gates.append(True)
    collage.approve(p, "c1", "still")
    a = collage.animate(p, "c1")
    im = Image.open(s["still"]).convert("RGB")
    ground = im.getpixel((5, 5))
    ov = next(o for o in p.edit().overlays if o.id == "collage_c1")
    check("collage: the gates hold until approved; a still on the ground; the assembly placed in order",
          all(gates) and ground[2] > 150 and ground[0] < 90 and [x["src"].split("_", 1)[-1] for x in ov.mg.data["pieces"]][0].startswith("week")
          and a["pieces"] == 3, f"gates {gates}, ground {ground}, order {[Path(x['src']).stem for x in ov.mg.data['pieces']]}")
    if RENDER:
        mg.still(mg.template_path("collage_assembly"), d / "assembled.png", width=540, height=960, t=3.8, data=ov.mg.data)
        px = Image.open(d / "assembled.png").convert("RGB").getpixel((270, 540))
        check("the assembly ends on the still's layout (Chrome)", px != ground, str(px))


def t_transitions() -> None:
    from vedit.render import render
    a, b = colour_clip(OUT / "red.mp4", "red"), colour_clip(OUT / "blue.mp4", "blue")
    got = {}
    for kind, dur in (("dip", 0.1), ("iris@0.3,0.4", 0.4), ("blur_swap", 0.25), ("zoom_through", 0.4)):
        e = Edit(name="t", canvas=Canvas(width=270, height=480, fps=30.0),
                 sources={"a": Source(id="a", path=str(a), kind="video", width=270, height=480, duration=3, fps=30, has_audio=True),
                          "b": Source(id="b", path=str(b), kind="video", width=270, height=480, duration=3, fps=30, has_audio=True)},
                 main=[Clip(id="c1", source="a", src_in=0.5, src_out=2.0),
                       Clip(id="c2", source="b", src_in=0.5, src_out=2.0, transition_in=Transition(type=kind, duration=dur))]).layout()
        tag = re.sub(r"\W", "_", kind)
        out = OUT / f"tr_{tag}.mp4"
        r = render(e, out, work_dir=OUT / f"wt_{tag}", burn_captions=False)
        png = OUT / f"tr_{tag}.png"
        ff("-ss", f"{e.main[1].start:.3f}", "-i", str(out), "-frames:v", "1", str(png))
        im = Image.open(png).convert("RGB")
        got[kind] = (r["duration"], im.getpixel((81, 192)), im.getpixel((265, 475)))
    dip, iris = got["dip"], got["iris@0.3,0.4"]
    check("dip cut: the outgoing shot darkened about 40% at the cut", 130 < dip[1][0] < 180 and dip[1][2] < 40, str(dip))
    check("iris from a point: the next shot near the point, the last one far from it", iris[1][2] > 200 and iris[2][0] > 200, str(iris))
    check("blur swap and zoom through render at full length", all(abs(got[k][0] - 3.0) < 0.1 for k in ("blur_swap", "zoom_through")),
          str({k: got[k][0] for k in got}))


def t_remake() -> None:
    from vedit import remake
    from vedit.render import render
    d = OUT / "remake"
    d.mkdir(parents=True, exist_ok=True)
    ff("-f", "lavfi", "-i", "testsrc2=s=320x568:r=30:d=2", "-f", "lavfi", "-i", "color=c=orange:s=320x568:r=30:d=1.5",
       "-f", "lavfi", "-i", "mandelbrot=s=320x568:r=30", "-f", "lavfi", "-i", "sine=frequency=330:duration=6.5",
       "-filter_complex", "[2:v]trim=duration=3,setpts=PTS-STARTPTS[m];[0:v][1:v][m]concat=n=3:v=1:a=0[v]",
       "-map", "[v]", "-map", "3:a", "-t", "6.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(d / "ref.mp4"))
    p = project("remake", colour_clip(d / "clip.mp4", "teal", size="320x568", dur=6.5))
    r = remake.plan(d / "ref.mp4", p)
    shots = json.loads((p.root / "remake" / "shots.json").read_text(encoding="utf-8"))["shots"]
    edges = [(round(s["t0"], 1), round(s["t1"], 1)) for s in shots]
    check("remake plan: the reference's shots are found and tabled", edges == [(0.0, 2.0), (2.0, 3.5), (3.5, 6.5)]
          and (p.root / "remake" / "plan.md").exists(), str(edges))
    out = p.root / "render" / "ours.mp4"
    render(p.edit().layout(), out, preview=True, work_dir=p.root / "render" / "work", burn_captions=False)
    c = remake.compare(d / "ref.mp4", p, render=out)
    check("remake compare: the reference and ours side by side at matched moments", Path(c["compare"]).exists() and c["moments"] == 3,
          f"{c['moments']} moments")


def t_reel() -> None:
    from vedit import reel
    t = reel.TEMPLATE
    html = (t / "vedit.html").read_text(encoding="utf-8")
    js = (t / "reel" / "reel.js").read_text(encoding="utf-8")
    check("the kinetic-reel template is adapted for vedit's renderer", '"three": "/__vendor/three/build/three.module.js"' in html
          and "window.__seek = (t) => frame(t);" in js and "from 'three'" in js and (t / "LICENSE-opus-video-skills").exists())
    d = OUT / "reel"
    d.mkdir(parents=True, exist_ok=True)
    p = project("reel", colour_clip(d / "clip.mp4", "black", size="320x180", dur=20.0))
    r = reel.new(p, "showreel")
    ov = next(o for o in p.edit().overlays if o.id == "reel_showreel")
    check("reel new: copied into the project and placed as a full-frame overlay", (p.root / ov.mg.file).exists()
          and abs(ov.duration - r["duration"]) < 1e-6 and ov.mg.alpha is False, f"{ov.mg.file}, {ov.duration}s")
    if RENDER:
        lt = mglint.lint(p.root / ov.mg.file, data={}, duration=17.0, width=960, height=540)
        check("the reel passes the runtime lint (WebGL, no script errors)", lt["clean"], "; ".join(lt["problems"][:3]))


def t_look_runtime() -> None:
    frame = OUT / "frame.png"
    ff("-f", "lavfi", "-i", "testsrc2=s=540x960", "-frames:v", "1", str(frame))
    bad = []
    for n in LOOK_TEMPLATES:
        meta = mg.templates()[n]
        r = mglint.lint(mg.template_path(n), data={"frame": str(frame)}, duration=float(meta["duration"]), width=540, height=960)
        if not r["clean"]:
            bad.append(f"{n}: {r['problems'][:2]}")
    check("the look templates pass the runtime lint (Chrome)", not bad, " | ".join(bad))


def _node(js: str):
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise RuntimeError(r.stderr[-600:])
    return json.loads(r.stdout)


def tone_wav(path: Path, pattern: list[tuple[float, bool]]) -> Path:
    """A test voice: a 220 Hz tone where True, silence where False (48 kHz mono)."""
    ins = []
    for dur, on in pattern:
        ins += ["-f", "lavfi", "-i", f"sine=f=220:r=48000:d={dur}" if on else f"anullsrc=r=48000:cl=mono:d={dur}"]
    n = len(pattern)
    ff(*ins, "-filter_complex", "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1,aformat=channel_layouts=mono",
       "-c:a", "pcm_s16le", str(path))
    return path


def t_character() -> None:
    from vedit.anim import character as ch
    from vedit.timeline import AudioClip
    rig = ROOT / "anim" / "character" / "moni" / "rig.js"
    ok = subprocess.run(["node", "--check", str(rig)], capture_output=True).returncode == 0
    emos, acts = ch.emotions(), ch.acts()
    check("Moni's rig compiles, with about 20 emotions and the acting cycles", ok and len(emos) >= 20 and
          {"wave", "point", "think", "write", "nod", "shrug", "cheer"} <= set(acts), f"{len(emos)} emotions, {len(acts)} acts")
    js = ("const M=require(" + json.dumps(str(rig)) + ");"
          "const tr={duration:6,words:[{w:'hello',t0:0.5,t1:0.9},{w:'\u09ae\u09a3\u09bf',t0:1.5,t1:2.0}],"
          "cues:[{t:0,emotion:'happy'},{t:3,act:'wave',dur:1.5}],seed:4};"
          "const a=M.at(0.62,tr),b=M.at(1.2,tr),c=M.at(1.62,tr),w=M.at(3.6,tr);"
          "let blinks=0;for(let t=0;t<6;t+=1/30){if(M.at(t,tr).blink>0.9)blinks++;}"
          "console.log(JSON.stringify({hello:M.visemes('hello'),moni:M.visemes('\u09ae\u09a3\u09bf'),"
          "bangla:M.visemes('\u09ac\u09be\u0982\u09b2\u09be'),onset:a.mouth.id,gap:b.mouth.id,bn:c.mouth.id,"
          "wave:w.arms.r[1]<0,same:JSON.stringify(M.at(2.3,tr))===JSON.stringify(M.at(2.3,tr)),blinks}));")
    r = _node(js)
    check("mouth shapes come from the spelling, Latin and Bangla", r["hello"] == ["S", "E", "L", "O"] and
          r["moni"] == ["M", "O", "L", "E"] and r["bangla"] == ["M", "A", "L", "A"], f"{r['hello']} {r['moni']} {r['bangla']}")
    check("the mouth moves on the words and rests in the gap; a performance is a pure function of time",
          r["onset"] != "X" and r["gap"] == "X" and r["bn"] != "X" and r["same"] and r["wave"] and r["blinks"] >= 1, str(r))

    # transcripts of every shape become lines and words on the voice's clock
    piece = {"duration": 4, "lines": [{"id": "hi", "text": "Hello there.", "t0": 0.5, "t1": 1.4,
                                       "words": [{"w": "Hello", "t0": 0.5, "t1": 0.9}, {"w": "there.", "t0": 1.0, "t1": 1.4}]}]}
    rec = {"words": [{"w": "Is", "s": 0.2, "e": 0.3}, {"w": "it?", "s": 0.35, "e": 0.6}, {"w": "Yes!", "s": 1.2, "e": 1.5}],
           "segments": [{"s": 0.2, "e": 0.6, "text": "Is it?"}, {"s": 1.2, "e": 1.5, "text": "Yes!"}]}
    bare = {"words": [{"w": "One.", "s": 0.1, "e": 0.4}, {"w": "Two", "s": 0.6, "e": 0.8}, {"w": "three.", "s": 0.9, "e": 1.2}]}
    shapes = [ch._norm(x) for x in (piece, rec, bare)]
    check("voice.json, a voice transcript and a recording's transcript all read as lines and words",
          [len(l) for l, _ in shapes] == [1, 2, 2] and [len(w) for _, w in shapes] == [2, 3, 3]
          and shapes[1][0][0]["text"] == "Is it?", str([[x["text"] for x in l] for l, _ in shapes]))
    cues = ch.auto_cues([{"text": "Hello friends", "t0": 0.5, "t1": 1.5}, {"text": "Can you see it?", "t0": 2, "t1": 3.2},
                         {"text": "\u0986\u09ae\u09b0\u09be \u09aa\u09be\u09b0\u09ac!", "t0": 3.5, "t1": 4.4},
                         {"text": "See you soon.", "t0": 5, "t1": 6}])
    got = [(c.get("emotion") or c.get("act")) for c in cues]
    check("default acting: a wave on a greeting, thinking on a question, open arms on an exclamation, a nod to close",
          got == ["happy", "wave", "curious", "think", "excited", "present", "happy", "nod"], str(got))

    d = OUT / "moni"
    d.mkdir(parents=True, exist_ok=True)
    wav = tone_wav(d / "vo.wav", [(0.5, False), (0.6, True), (0.6, False), (0.6, True), (0.7, False)])
    env = ch.envelope(wav, 0.0, 3.0)
    on, off = max(env[18:30]), max(env[45:51])
    check("the jaw follows the voice's loudness: open on the sound, shut in the silence", on > 0.8 and off < 0.05,
          f"tone {on:.2f}, silence {off:.2f}")

    p = project("moni", colour_clip(d / "clip.mp4", "gray", size="270x480", dur=6.0))
    tj = d / "vo.transcript.json"
    tj.write_text(json.dumps({"words": [{"w": "Hello", "s": 0.5, "e": 1.1}, {"w": "friends!", "s": 1.7, "e": 2.3}],
                              "segments": [{"s": 0.5, "e": 2.3, "text": "Hello friends!"}]}), encoding="utf-8")
    e = p.edit()
    e.sources["vo"] = Source(id="vo", path=str(wav), kind="audio", duration=3.0, transcript=str(tj))
    e.audio.append(AudioClip(id="vo1", source="vo", start=1.0, role="vo"))
    p.save_edit(e)
    res = ch.perform(p, bubble=True, keyline=True)
    ov = next(o for o in p.edit().overlays if o.id == res["overlay"])
    trk = ov.mg.data["track"]
    check("perform lines Moni up with the voice-over clip and places an overlay with words, loudness and cues",
          abs(ov.start - 1.1) < 1e-6 and abs(trk["words"][0]["t0"] - 0.4) < 1e-6 and trk["env"] and trk["keyline"]
          and [c.get("act") for c in trk["cues"] if c.get("act")] == ["wave", "nod"] and ov.mg.data["bubble"]
          and "root.MONI = api" in (p.root / ov.mg.file).read_text(encoding="utf-8")
          and 'src="rig.js"' not in (p.root / ov.mg.file).read_text(encoding="utf-8"),
          f"start {ov.start}, {len(trk['words'])} words, cues {[c.get('emotion') or c.get('act') for c in trk['cues']]}")
    bad = None
    try:
        ch.perform(p, cues=[{"t": 0.5, "emotion": "furious"}], dry_run=True)
    except Exception as exc:
        bad = str(exc)
    check("an unknown emotion is refused by name", bad is not None and "furious" in bad, bad or "accepted")

    from vedit.anim import pieces
    from vedit.anim.build import DEFAULT, build
    pieces.new(p, "moni_piece", style="cut-paper")
    pd = pieces.piece_dir(p, "moni_piece")
    meta = json.loads((pd / "piece.json").read_text(encoding="utf-8"))
    order = list(meta.get("build") or DEFAULT)
    order.insert(order.index("kit/core.js") + 1, "character/moni/rig.js")
    meta["build"] = order
    (pd / "piece.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    b_ = build(pd)
    html = (pd / "index.html").read_text(encoding="utf-8")
    check("an animated piece builds with Moni cast in (character/moni/rig.js from the kit)",
          "root.MONI = api" in html and "fromVoice" in html and html.index("root.MONI = api") < html.index("const STYLE"),
          f"{b_['parts']} parts, {b_['bytes']} bytes")
    if RENDER:
        sheet = ch.sheet(d / "moni_sheet.png")
        st = ch.still(d / "sticker.png", emotion="joyful", act="wave", transparent=True, width=600, height=600,
                      say="\u09b9\u09cd\u09af\u09be\u09b2\u09cb \u09ac\u09a8\u09cd\u09a7\u09c1\u09b0\u09be!")
        im = Image.open(st).convert("RGBA")
        check("the model sheet renders; a sticker comes out transparent around Moni (Bangla bubble)",
              Image.open(sheet).size == (2400, 2380) and im.getpixel((2, 2))[3] == 0 and im.getpixel((300, 470))[3] == 255,
              f"corner alpha {im.getpixel((2, 2))[3]}, body alpha {im.getpixel((300, 470))[3]}")
        frames = {}
        for t in (0.55, 1.05):                            # inside "Hello" (a vowel) and in the pause after it
            f = d / f"perform_{int(t * 100)}.png"
            mg.still(p.root / ov.mg.file, f, width=540, height=960, t=t, data=ov.mg.data)
            frames[t] = Image.open(f).convert("RGBA")
        x, y, h = ov.mg.data["place"]["x"], ov.mg.data["place"]["y"], ov.mg.data["place"]["h"]
        sc = h * 960 / 262
        box = (int(x * 540 - 24 * sc), int(y * 960 - 80 * sc), int(x * 540 + 24 * sc), int(y * 960 - 40 * sc))   # rig y 42..82
        crops = [frames[t].crop(box).convert("RGB") for t in (0.55, 1.05)]
        bright = [sum(c.split()[0].histogram()[170:]) for c in crops]     # teeth and tongue show only when it is open
        check("on the word the mouth is open (teeth and tongue show) and in the pause it is shut", bright[0] > 15 and bright[1] < 5,
              f"teeth/tongue pixels in the mouth box: word {bright[0]}, pause {bright[1]}")
        chk = ch.check(p, ov.id, out=d / "lipsync.png")
        check("the lip-sync sheet renders frames at the word onsets and the pause", Path(chk["sheet"]).exists() and chk["frames"] >= 3,
              f"{chk['frames']} frames")
        lt = mglint.lint(p.root / ov.mg.file, data=ov.mg.data, duration=ov.duration, width=540, height=960)
        check("the stage passes the runtime lint (no clock, no errors, the same frame twice)", lt["clean"], "; ".join(lt["problems"][:3]))


def main() -> int:
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    parts = [t_catalog, t_looks, t_style_apply, t_collage, t_transitions, t_remake, t_reel, t_character] + \
        ([t_look_runtime] if RENDER else [])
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
