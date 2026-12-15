"""
Voice the narration of a Manim scene with any TTS engine, then mix it onto the render.

    python voiceover.py test "A sample sentence."   # one clip from the configured voice: listen, check the pace
    python voiceover.py tts                          # voice every `self.say(...)` line in the scene
    manim -qh <scene>.py <Class>                     # render; each beat waits for its clip
    python voiceover.py mix                          # lay the clips onto the video with ffmpeg
    python voiceover.py verify                       # check format, sync and loudness of the result

Settings live in video.json beside this file:

    {
      "scene": "my_topic.py",
      "class": "MyTopic",
      "tts": {"backend": "kokoro", "voice": "af_heart", "speed": 1.0,
              "python": ".venv-tts/bin/python"}
    }

The engines are in tts_backends.py. `tts.python` is optional: when the engine
lives in its own environment (Kokoro needs Python 3.10-3.12, for instance),
`test` and `tts` re-run themselves under that interpreter. `mix` and `verify`
only need ffmpeg.

`tts` reads the lines straight from the scene's `self.say("caption", voice="spoken")`
calls (speaking `voice=` when given) and caches clips by engine settings plus
spoken text, so after editing a line only that line is re-voiced. Render again
after `tts`: the scene reads voiceover/manifest.json to time each beat.
"""

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "video.json"
VOICE_DIR = HERE / "voiceover"
LEAD_IN = 0.1  # seconds between a beat starting and its line being heard
SAMPLE_RATE = 48000
TRIM = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05"
SYNC_TOLERANCE = 0.15


def load_config():
    if not CONFIG.exists():
        sys.exit(f'No {CONFIG.name} beside voiceover.py. Write one first, e.g. '
                 f'{{"scene": "my_topic.py", "class": "MyTopic", "tts": {{"backend": "say"}}}}')
    return json.loads(CONFIG.read_text())


def scene_file(config):
    return HERE / config["scene"]


def default_video(config):
    return HERE / "media" / "videos" / Path(config["scene"]).stem / "1080p60" / f"{config['class']}.mp4"


def default_output(config):
    return HERE / f"{config['class']}_voiced.mp4"


def run_under_tts_python(config):
    """Re-run this command under the engine's own interpreter, if one is configured."""
    python = config.get("tts", {}).get("python")
    if not python:
        return
    # abspath, not resolve(): a venv's bin/python is a symlink, and following it
    # to the base interpreter would lose the venv's packages.
    target = os.path.abspath(os.path.join(HERE, python))
    if not os.path.exists(target):
        sys.exit(f"tts.python points to {target}, which doesn't exist.")
    if os.path.abspath(sys.executable) != target:
        os.execv(target, [target, str(Path(__file__).resolve()), *sys.argv[1:]])


def get_backend(config):
    sys.path.insert(0, str(HERE))
    from tts_backends import BackendError, load_backend

    try:
        return load_backend(config.get("tts", {}), root=HERE), BackendError
    except BackendError as err:
        sys.exit(str(err))


def narration_lines(path):
    """(caption, spoken) for every `self.say(...)` call in the scene, in source order."""
    tree = ast.parse(path.read_text())
    calls = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "say"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
    ]
    calls.sort(key=lambda n: (n.lineno, n.col_offset))
    lines = []
    for call in calls:
        text = call.args[0].value
        voice = next((k.value.value for k in call.keywords if k.arg == "voice" and isinstance(k.value, ast.Constant)), None)
        lines.append((text, voice or text))
    return lines


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(out.stdout.strip())


def trim(src, wav):
    """Strip leading/trailing silence so the clip's length is exactly its speech."""
    ffmpeg("-i", src, "-af", f"{TRIM},areverse,{TRIM},areverse", "-ar", SAMPLE_RATE, "-ac", 1, wav)


def speak(backend, errors, text, raw, previous_text=None, next_text=None):
    try:
        backend.ensure_loaded()
        backend.synthesize(text, raw, previous_text=previous_text, next_text=next_text)
    except errors as err:
        sys.exit(str(err))


# ── Commands ─────────────────────────────────────────────────────────────────

def test(args):
    config = load_config()
    run_under_tts_python(config)
    backend, errors = get_backend(config)
    VOICE_DIR.mkdir(exist_ok=True)
    raw = VOICE_DIR / f"test.src.{backend.ext}"
    wav = VOICE_DIR / "test.wav"
    speak(backend, errors, args.text, raw)
    trim(raw, wav)
    seconds = duration(wav)
    words = len(args.text.split())
    print(f"{backend.name} / {backend.voice}: {seconds:.2f}s for {words} words = {words / seconds:.2f} words/s")
    print(f"Listen: {wav}")


def tts(_args):
    config = load_config()
    run_under_tts_python(config)
    backend, errors = get_backend(config)
    VOICE_DIR.mkdir(exist_ok=True)
    lines = narration_lines(scene_file(config))
    if not lines:
        sys.exit(f"No self.say(...) lines found in {config['scene']}.")

    clips, claimed = [], set()
    for i, (text, spoken) in enumerate(lines):
        tag = hashlib.sha1(json.dumps([backend.cache_id(), spoken], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]
        stem = f"{i + 1:03d}_{tag}"
        wav = VOICE_DIR / f"{stem}.wav"

        if not wav.exists():  # same line at a new position: renumber its clip (or copy it, if repeated)
            existing = sorted(VOICE_DIR.glob(f"*_{tag}.wav"))
            free = [p for p in existing if p.name not in claimed]
            source = (free or existing or [None])[0]
            if source is not None:
                for old in VOICE_DIR.glob(f"{source.stem}.*"):
                    new = VOICE_DIR / old.name.replace(source.stem, stem, 1)
                    if free:
                        old.rename(new)
                    else:
                        shutil.copy(old, new)
        claimed.add(wav.name)
        if not wav.exists():
            print(f"  voicing {i + 1:3d}/{len(lines)}: {text[:70]}{'…' if len(text) > 70 else ''}", flush=True)
            raw = VOICE_DIR / f"{stem}.src.{backend.ext}"
            previous_text = lines[i - 1][1] if i > 0 else None
            next_text = lines[i + 1][1] if i + 1 < len(lines) else None
            speak(backend, errors, spoken, raw, previous_text, next_text)
            trim(raw, wav)
        clips.append(dict(index=i + 1, text=text, spoken=spoken, file=wav.name, duration=round(duration(wav), 3)))

    keep = {Path(c["file"]).stem for c in clips}
    for stale in VOICE_DIR.glob("[0-9][0-9][0-9]_*"):
        if stale.name.split(".")[0] not in keep:
            stale.unlink()

    speech = sum(c["duration"] for c in clips)
    words = sum(len(c["spoken"].split()) for c in clips)
    manifest = dict(engine=backend.cache_id(), words_per_second=round(words / speech, 3), clips=clips)
    (VOICE_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(f"{len(clips)} clips, {speech:.1f}s of speech ({words / speech:.2f} words/s) → {VOICE_DIR.name}/")
    print("Next: render the scene (beats now follow these clips), then `python voiceover.py mix`.")


def mix(args):
    config = load_config()
    video = Path(args.video).resolve() if args.video else default_video(config)
    timing_file = video.with_suffix(".timing.json")
    if not timing_file.exists():
        sys.exit(f"No {timing_file.name} beside {video}. Render the scene first.")
    timing = json.loads(timing_file.read_text())
    clips = {c["text"]: c for c in json.loads((VOICE_DIR / "manifest.json").read_text())["clips"]}

    missing = [line["text"] for line in timing["lines"] if line["text"] not in clips]
    if missing:
        sys.exit("No clip for:\n  " + "\n  ".join(missing) + "\nRun `python voiceover.py tts`, then render again.")
    for n, line in enumerate(timing["lines"], 1):
        room = line["end"] - line["start"] - LEAD_IN
        over = clips[line["text"]]["duration"] - room
        if over > 0.05:
            print(f"warning: line {n} is {over:.2f}s longer than its beat; render again after `tts`.")

    inputs, chains = ["-i", video], []
    for k, line in enumerate(timing["lines"], 1):
        inputs += ["-i", VOICE_DIR / clips[line["text"]]["file"]]
        chains.append(f"[{k}:a]adelay={round((line['start'] + LEAD_IN) * 1000)}:all=1[v{k}]")
    n = len(timing["lines"])
    length = duration(video)
    chains.append(
        "".join(f"[v{k}]" for k in range(1, n + 1))
        + f"amix=inputs={n}:normalize=0:dropout_transition=0,"
        "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,"
        f"apad,atrim=0:{length:.3f},aresample={SAMPLE_RATE},aformat=channel_layouts=stereo[voice]"
    )
    out = Path(args.output).resolve() if args.output else default_output(config)
    ffmpeg(*inputs, "-filter_complex", ";".join(chains), "-map", "0:v", "-map", "[voice]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    srt = video.with_suffix(".srt")
    if srt.exists():
        shutil.copy(srt, out.with_suffix(".srt"))
    shutil.copy(timing_file, out.with_suffix(".timing.json"))
    print(f"Wrote {out.name} ({length:.1f}s) with {n} voice clips.")


def verify(args):
    config = load_config()
    out = Path(args.video).resolve() if args.video else default_output(config)
    if not out.exists():
        sys.exit(f"{out} doesn't exist yet; run `python voiceover.py mix` first.")
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
         "-of", "json", str(out)], check=True, capture_output=True, text=True).stdout)
    video = next((s for s in probe["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in probe["streams"] if s["codec_type"] == "audio"), {})
    print(f"format:   {video.get('width')}x{video.get('height')} @ {video.get('r_frame_rate')} fps, "
          f"{video.get('codec_name')} + {audio.get('codec_name')}, {float(probe['format']['duration']):.1f}s")

    ok = True
    timing_file = out.with_suffix(".timing.json")
    if timing_file.exists():
        lines = json.loads(timing_file.read_text())["lines"]
        log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(out), "-af", "silencedetect=noise=-40dB:d=0.7", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
        offsets = []
        for line in lines[1:]:  # the first line starts the audio, so silencedetect can't see it
            want = line["start"] + LEAD_IN
            if ends:
                offsets.append(min(abs(e - want) for e in ends))
        if offsets:
            worst = max(offsets)
            ok = worst <= SYNC_TOLERANCE
            print(f"sync:     {len(offsets)} lines, median offset {statistics.median(offsets):.3f}s, "
                  f"worst {worst:.3f}s ({'ok' if ok else 'CHECK: over ' + str(SYNC_TOLERANCE) + 's'})")
    else:
        print("sync:     skipped (no timing file beside the output)")

    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(out), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[0-9.]+) LUFS", log)
    if lufs:
        print(f"loudness: {lufs[-1]} LUFS integrated (target about -16 for YouTube)")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("test", help="voice one sample line and report its pace")
    t.add_argument("text", nargs="?", default="This is how the narration of the video will sound.")
    t.set_defaults(run=test)
    sub.add_parser("tts", help="voice every narration line in the scene").set_defaults(run=tts)
    m = sub.add_parser("mix", help="mix the clips onto a rendered video")
    m.add_argument("video", nargs="?", help="rendered video (default: the 1080p60 render)")
    m.add_argument("-o", "--output", help="output file (default: <Class>_voiced.mp4)")
    m.set_defaults(run=mix)
    v = sub.add_parser("verify", help="check format, sync and loudness of the voiced video")
    v.add_argument("video", nargs="?", help="voiced video (default: <Class>_voiced.mp4)")
    v.set_defaults(run=verify)
    args = parser.parse_args()
    args.run(args)
