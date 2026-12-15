"""v2.1 phase 10 checks: music, sound and voice. Run from the skill root:

    scripts/.venv/Scripts/python.exe tests/test_phase10.py [--only name,name]

Needs the instrument packs and the Spleeter model (asked first, then `vedit models get ...`) and the voice tools.
Everything renders small: real-instrument scores of 30 s, a 20 s separation, a 3-line dub. Parts:
sampler, score, drops, sfx, check, separate, voicestudio, dub.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["VEDIT_PERSONAL_DIR"] = str(ROOT / "tests" / "out" / "personal_test")

import numpy as np  # noqa: E402

from vedit import checks, music, sampler, score  # noqa: E402
from vedit.media import ffmpeg  # noqa: E402

OUT = ROOT / "tests" / "out" / "p10"
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""), flush=True)


def ff(*args: str) -> None:
    p = subprocess.run([ffmpeg(), "-v", "error", "-y", *args], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-800:])


def vedit(*args: str) -> dict | list:
    exe = ROOT / "scripts" / ".venv" / "Scripts" / "vedit.exe"
    p = subprocess.run([str(exe), *args], capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if p.returncode:
        raise RuntimeError(f"vedit {' '.join(args)}: {p.stderr[-800:]}")
    return json.loads(p.stdout)


def part(name: str) -> bool:
    return not ONLY or name in ONLY


# ------------------------------------------------------------------ sampler

def t_sampler() -> None:
    libs = sampler.libs_ready()
    check("the five sample libraries are installed", sorted(libs) == sorted(sampler.PACKS), ", ".join(libs))
    ready = sampler.instruments(ready_only=True)
    check("every registered instrument can play", len(ready) == len(sampler.REG), f"{len(ready)} of {len(sampler.REG)}")
    x = sampler.note("cellos", "D3", 1.0, vel=0.7)
    check("a note: held 1 s plus its release, at a sane level", 1.0 <= len(x) / sampler.SR <= 1.6 and 0.05 < np.abs(x).max() < 1.0,
          f"{len(x) / sampler.SR:.2f} s, peak {np.abs(x).max():.2f}")
    y = sampler.note("erhu", "A4", 8.0, vel=0.7)
    z = sampler.load("erhu").pick(sampler.midi("A4"), 0.7)
    seg = y[int(1.5 * sampler.SR):int(7.5 * sampler.SR)]
    d = np.abs(np.diff(seg))
    check("a note held past its recording is extended without clicks", len(y) / sampler.SR >= 8.0 and d.max() < 3 * np.percentile(d, 99.5),
          f"{len(y) / sampler.SR:.1f} s from a {z['n'] / z['sr']:.1f} s sample")
    k = sampler.hit("drum_kit", "kick", 0.8)
    check("percussion by variant (drum kit kick)", 0.05 < np.abs(k).max() < 1.5 and len(k) > 0.1 * sampler.SR)
    cr = sampler.credits(["piano", "drum_kit", "violins"])
    check("CC BY instruments give their credit lines, CC0 ones a thanks line",
          any("Salamander" in c for c in cr) and any("MuldjordKit" in c for c in cr) and any("CC0" in c for c in cr), str(len(cr)))


# ------------------------------------------------------------------ score

def t_score() -> None:
    same = all(score.compose(30.0, mood=m, payoff=21.0, chapters=[10.0], seed="t")[0]
               == score.arrange(30.0, mood=m, payoff=21.0, chapters=[10.0], seed="t")[0] for m in score.moods())
    check("the synth score is unchanged by the real-instrument engine", same)
    for mood in ("warm", "epic", "lofi"):
        t0 = time.time()
        js, info, ev = score.arrange(30.0, mood=mood, payoff=21.0, chapters=[10.0], seed="t")
        audio, used = score.render_real(ev, score.moods()[mood], info, 30.0, seed="t")
        f = sampler.write_wav(OUT / f"score_{mood}.wav", audio)
        po = checks.payoff(f, window=(21.0, 21.5))
        rms = 20 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-9)
        check(f"{mood} on real instruments: silence before the payoff, the loudest moment on it, about -17 dBFS",
              po.get("silence_ok") and po.get("in_window") and abs(rms + 17) < 2.0,
              f"{time.time() - t0:.0f} s, {rms:.1f} dBFS, {po}, {len(used)} instruments")
    moods = vedit("score", "moods")
    check("every mood names an orchestra and needs nothing more", all(not v["needs"] for v in moods.values()),
          ", ".join(f"{k}: {len(v['real'])}" for k, v in moods.items()))


# ------------------------------------------------------------------ drops and music fit

def _track(path: Path, drop: float = 8.0, dur: float = 20.0) -> None:
    from vedit.audio import write_wav
    SR = 48000
    t = np.arange(int(dur * SR)) / SR
    x = 0.05 * np.sin(2 * np.pi * 220 * t)
    beat = 0.5
    for k in np.arange(drop, dur, beat):
        i = int(k * SR)
        tt = np.arange(min(int(0.35 * SR), len(x) - i)) / SR
        x[i:i + len(tt)] += 0.6 * np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
    x[int(drop * SR):] += 0.15 * np.sin(2 * np.pi * 55 * t[int(drop * SR):])
    write_wav((x / np.abs(x).max() * 0.8).astype(np.float32), path)


def t_drops() -> None:
    tr = OUT / "track.wav"
    _track(tr)
    d = music.drops(tr)
    check("the drop is found where the bass comes in (8.0 s)", d["drops"] and abs(d["drops"][0]["t"] - 8.0) < 0.06,
          str(d["drops"][:2]))
    from vedit.project import find, init
    from vedit.timeline import Clip, Marker
    proj = OUT / "fit"
    proj.mkdir(parents=True, exist_ok=True)
    ff("-f", "lavfi", "-i", "color=c=gray:s=320x568:r=30:d=30", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "30",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(proj / "clip.mp4"))
    p = init(proj / "clip.mp4", ratio="9:16", force=True)
    e = p.edit()
    e.main = [Clip(id="a", source=next(iter(e.sources)), src_in=0.0, src_out=30.0)]
    e.markers.append(Marker(id="payoff", t=20.0, name="payoff"))
    p.save_edit(e.layout())
    r = music.fit(find(proj / "edit"), str(tr))
    e = find(proj / "edit").edit().layout()
    a = next(x for x in e.audio if x.id == r["clip"])
    lands = a.start + (r["drop"]["t"] - a.src_in)
    check("music fit: the drop lands on the payoff marker", abs(lands - 20.0) < 0.06, f"clip at {a.start}s from {a.src_in}s: {r['notes']}")


# ------------------------------------------------------------------ sfx

def t_sfx() -> None:
    from vedit.audio import synth
    kinds = ("stamp", "key", "typing", "clicks_run", "scratch", "switch_off", "drum_hit", "boom_low", "riser_long", "whoosh_deep")
    bad = []
    for k in kinds:
        x = synth(k)
        if np.isnan(x).any() or not 0.8 < np.abs(x).max() < 0.95:
            bad.append(k)
    check("ten new code-made sounds (reel-kit's set)", not bad, ", ".join(bad) or ", ".join(kinds))
    r = synth("riser_long")
    q = len(r) // 4
    lv = [float(np.sqrt(np.mean(r[i * q:(i + 1) * q] ** 2))) for i in range(4)]
    check("the long riser rises; the low boom decays", lv[0] < lv[1] < lv[2] < lv[3] and synth("boom_low")[:4800].std() > synth("boom_low")[-4800:].std())


# ------------------------------------------------------------------ voice check

def t_check() -> None:
    from vedit.voice import check as vc
    from vedit.voice import engine
    cases = [("We grew 47 percent in 2025.", "we grew forty-seven percent in twenty twenty five", True),
             ("We grew 47 percent in 2025.", "we grew seventy-four percent in 2025", False),
             ("Ask Rafiq about the edit.", "ask about the edit", False),
             ("It costs 1,250 taka.", "it costs one thousand two hundred and fifty taka", True),
             ("আমরা ৪৭ জন ছিলাম।", "আমরা 47 জন ছিলাম", True)]
    wrong = [c for c in cases if vc.compare(c[0], c[1], "bn" if "আ" in c[0] else "en")["ok"] != c[2]]
    check("voice check compares numbers by value, names and words", not wrong, str(wrong[:1]))
    # planted: the voice says 74 where the script says 47, and skips the name
    d = OUT / "vc"
    d.mkdir(parents=True, exist_ok=True)
    res = engine.say("We grew seventy-four percent this year. Ask about the edit.", d / "vo.wav", "kokoro:af_heart")
    tr = json.loads(Path(res["transcript"]).read_text(encoding="utf-8"))
    tr["segments"][0]["text"] = "We grew 47 percent this year."
    tr["segments"][1]["text"] = "Ask Rafiq about the edit."
    rep = vc.check_file(d / "vo.wav", tr)
    probs = " | ".join(p for r in rep["lines"] for p in r["problems"])
    check("a planted wrong number and a skipped name are caught", rep["failing"] == 2 and "47" in probs and "Rafiq" in probs, probs)
    engine.say("We grew forty-seven percent this year. Ask Rafiq about the edit.", d / "ok.wav", "kokoro:af_heart")
    rep2 = vc.check_file(d / "ok.wav")
    heard = rep2["lines"][1]["heard"].lower().replace(",", "").split()
    alias = heard[heard.index("ask") + 1] if "ask" in heard and heard.index("ask") + 1 < len(heard) else ""
    if rep2["failing"] and alias and alias != "rafiq":     # Whisper spells the name its own way: teach it once
        vc.remember([f"Rafiq={alias}"])
        rep2 = vc.check_file(d / "ok.wav")
    check("a correct take passes (with the name's ASR spelling taught once when Whisper needs it)", rep2["failing"] == 0,
          json.dumps([r["heard"] for r in rep2["lines"]])[:160] + (f"; alias Rafiq={alias}" if alias != "rafiq" else ""))


# ------------------------------------------------------------------ separation

def t_separate() -> None:
    from vedit.separate import _pcm, split
    from vedit.voice import engine
    d = OUT / "sep"
    d.mkdir(parents=True, exist_ok=True)
    engine.say("Every edit starts with a promise. We cut the pauses and let the music carry the story.", d / "voice.wav",
               "kokoro:af_heart")
    bed = OUT / "score_warm.wav"
    if not bed.exists():
        js, info, ev = score.arrange(30.0, mood="warm", payoff=21.0, seed="t")
        sampler.write_wav(bed, score.render_real(ev, score.moods()["warm"], info, 30.0, seed="t")[0])
    ff("-i", str(d / "voice.wav"), "-i", str(bed), "-filter_complex",
       "[0:a]aresample=44100,pan=stereo|c0=c0|c1=c0,apad=whole_dur=20[v];[1:a]aresample=44100,atrim=0:20,volume=0.5[m];"
       "[v][m]amix=inputs=2:normalize=0[o]", "-map", "[o]", "-t", "20", "-c:a", "pcm_s16le", str(d / "mix.wav"))
    r = split(d / "mix.wav")
    m = subprocess.run([ffmpeg(), "-v", "error", "-i", str(bed), "-af", "atrim=0:20,volume=0.5", "-ac", "2", "-ar", "44100",
                        "-f", "s16le", "pipe:1"], capture_output=True).stdout
    mref = np.frombuffer(m, np.int16).reshape(-1, 2).T.astype(np.float32).mean(0) / 32768
    bg = _pcm(Path(r["background"])).mean(0)
    n = min(len(mref), len(bg))
    corr = float(np.corrcoef(mref[:n], bg[:n])[0, 1])
    v = _pcm(Path(r["voice"])).mean(0)
    quiet = 20 * np.log10(np.sqrt(np.mean(v[int(8 * 44100):] ** 2)) + 1e-9)
    check("Spleeter separates a voice from the music (background back, no voice where none was)", corr > 0.9 and quiet < -45,
          f"background corr {corr:.3f}, voice stem after the line {quiet:.0f} dBFS, {r['seconds']} s")


# ------------------------------------------------------------------ VoiceStudio (a stand-in server)

class _VS(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.endswith("/audio/voices"):
            body = json.dumps({"voices": [{"id": "test_voice", "model": "kokoro"}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n) or b"{}")
        _VS.seen.append(req)
        src = OUT / "vs_src.wav"
        body = src.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "audio/wav")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


_VS.seen = []


def t_voicestudio() -> None:
    from vedit.voice import engine
    ff("-f", "lavfi", "-i", "sine=frequency=330:sample_rate=24000:duration=1.2", "-ac", "1", str(OUT / "vs_src.wav"))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _VS)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.environ["VEDIT_VOICESTUDIO_URL"] = f"http://127.0.0.1:{srv.server_address[1]}/v1"
    try:
        ids = [r["id"] for r in engine.list_voices(ready_only=True) if r["backend"] == "voicestudio"]
        check("VoiceStudio's voices appear when it is running", ids == ["voicestudio:kokoro/test_voice"], str(ids))
        r = engine.say("Hello there. This comes from VoiceStudio.", OUT / "vs.wav", "voicestudio:kokoro/test_voice",
                       language="en", align="proportional")
        sent = _VS.seen[:2]
        check("a VoiceStudio voice speaks through its local API (OpenAI-style request)",
              Path(r["audio"]).exists() and len(sent) == 2 and sent[0].get("voice") == "test_voice" and sent[0].get("model") == "kokoro",
              f"{r['duration']} s, {len(_VS.seen)} requests")
        lic = engine.row("voicestudio:omnivoice/me")
        check("OmniVoice through VoiceStudio is flagged non-commercial", lic["commercial"] == "no", lic["licence"][:60])
    finally:
        srv.shutdown()
        os.environ.pop("VEDIT_VOICESTUDIO_URL", None)


# ------------------------------------------------------------------ dub

def t_dub() -> None:
    from vedit import dub
    from vedit.project import find, init
    from vedit.timeline import Clip
    from vedit.voice import engine
    d = OUT / "dub"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    res = engine.say("Every edit starts with a promise. We cut the pauses and keep the best take. Then the music carries "
                     "the story.", d / "speech.wav", "kokoro:af_heart", lead=0.3)
    bed = OUT / "score_warm.wav"
    ff("-i", str(d / "speech.wav"), "-i", str(bed), "-filter_complex",
       "[0:a]apad=whole_dur=14[v];[1:a]atrim=0:14,volume=0.35[m];[v][m]amix=inputs=2:normalize=0[o]",
       "-f", "lavfi", "-i", "color=c=gray:s=320x568:r=30:d=14", "-map", "2:v", "-map", "[o]", "-t", "14",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(d / "talk.mp4"))
    p = init(d / "talk.mp4", ratio="9:16", force=True)
    e = p.edit()
    sid = next(iter(e.sources))
    e.sources[sid].transcript = res["transcript"]                  # the words are known: the voice that made them
    e.main = [Clip(id="a", source=sid, src_in=0.0, src_out=14.0)]
    p.save_edit(e.layout())
    p = find(d / "edit")
    pl = dub.plan(p, "bn")
    doc = json.loads(Path(pl["file"]).read_text(encoding="utf-8"))
    bn = ["প্রতিটি এডিট শুরু হয় একটি প্রতিশ্রুতি দিয়ে।", "আমরা বিরতি কাটি, সেরা টেকটা রাখি।", "তারপর গান গল্পটা বয়ে নিয়ে যায়।"]
    check("dub plan: one line per sentence, each with its slot and a length budget", len(doc["lines"]) == 3 and all(
        r["slot"] > 0.5 and r["budget_chars"] > 5 for r in doc["lines"]), str([(r["slot"], r["budget_chars"]) for r in doc["lines"]]))
    for r, text in zip(doc["lines"], bn):
        r["to"] = text
    Path(pl["file"]).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    t0 = time.time()
    out = dub.make(p, "bn", "bn_coqui:female", background="separate")
    first = [(r["id"], r["slot"], r["speech"], r["tempo"], r["status"]) for r in out["lines"]]
    shorter = {1: "প্রতিটি এডিট একটা প্রতিশ্রুতি।", 2: "আমরা বিরতি কাটি, সেরাটা রাখি।", 3: "তারপর গান গল্প টানে।"}
    if out["rephrase"]:                                  # Claude's step: the lines the dub reports get shorter
        doc = json.loads(Path(pl["file"]).read_text(encoding="utf-8"))
        for r in doc["lines"]:
            if r["id"] in out["rephrase"]:
                r["to"] = shorter[r["id"]]
        Path(pl["file"]).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        out = dub.make(p, "bn", "bn_coqui:female", background="separate")
    fits = [r for r in out["lines"] if r["status"] in ("ok", "fitted")]
    check("dub make: lines fit their slots (rate, then at most 1.15x); long ones are reported and fit once shortened",
          len(fits) == 3 and all(r["tempo"] <= 1.15 for r in out["lines"]),
          f"first {first}; then {[(r['id'], r['speech'], r['status']) for r in out['lines']]}; {time.time() - t0:.0f} s")
    from vedit.project import Project
    de = Project(p.root, edit_file=Path(out["edit"])).edit()
    bgc = [a for a in de.audio if a.role == "ambience"]
    check("the dubbed edit: original speech muted, the dub as voiceover, the separated background under it, Bangla captions",
          all(c.mute for c in de.main) and any(a.id == "dub_bn" for a in de.audio) and bgc and de.captions.language == "bn",
          f"{len(bgc)} background clip(s); {out['notes']}")
    from vedit.render import render
    r = render(de.layout(), d / "dub.mp4", preview=True, work_dir=d / "work", burn_captions=False, project_root=p.root)
    x = subprocess.run([ffmpeg(), "-v", "error", "-i", r["output"], "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1"],
                       capture_output=True).stdout
    a = np.frombuffer(x, np.int16).astype(np.float32) / 32768
    late = 20 * np.log10(np.sqrt(np.mean(a[int(11.5 * 16000):int(13.5 * 16000)] ** 2)) + 1e-9)
    check("the render carries the dub and the kept music", Path(r["output"]).exists() and late > -45,
          f"music after the last line {late:.0f} dBFS")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("sampler", t_sampler), ("score", t_score), ("drops", t_drops), ("sfx", t_sfx), ("check", t_check),
                     ("separate", t_separate), ("voicestudio", t_voicestudio), ("dub", t_dub)):
        if part(name):
            try:
                fn()
            except Exception as exc:                  # a part that crashes is a failure, the rest still run
                check(f"{name} ran", False, f"{type(exc).__name__}: {str(exc)[:300]}")
    shutil.rmtree(ROOT / "tests" / "out" / "personal_test", ignore_errors=True)
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
