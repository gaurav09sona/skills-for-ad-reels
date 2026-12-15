# Runnable script templates

This skill installs as pure markdown, so the runnable Python templates live here as code
blocks (not as separate executable files). To use one: copy its code into a `.py` file (or
write it out with your editor), edit the `CONFIG` block at the top, and run it with `FAL_KEY`
in the environment:

```bash
set -a; source .env.local; set +a          # provides FAL_KEY (never print/commit it)
nohup python3 the_script.py > run.log 2>&1 &   # long batches; poll run.log for DONE
```

Requires Python 3 with `fal_client` and `Pillow`; `ffmpeg` / `ffprobe` for assembly. Run in
pipeline order: build_scenes -> gen_clips -> assemble -> add_music_sfx.

## `build_scenes.py`

```python
"""Stage 1: scene images + single-pass TTS + STT timestamp mapping.

Fill SEG with (narration, image_prompt, motion_prompt) triples. Run with FAL_KEY in env:
    nohup python3 build_scenes.py > build.log 2>&1 &
Outputs: WORKDIR/scenes.json, WORKDIR/assets/narration_full.mp3, WORKDIR/assets/imgNN.jpg
"""
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import fal_client

# ---------------- CONFIG ----------------
WORKDIR = "/tmp/myvideo"
VOICE_ID = "YOUR_ELEVENLABS_VOICE_ID"   # stock voice id or one from fal-ai/elevenlabs/clone-voice
LANG_TTS, LANG_STT = "en", "eng"        # TTS uses ISO 639-1; scribe uses 3-letter
LORA_URL = "https://.../krea2_lora_step_1000.safetensors"   # your trained LoRA (see krea2-lora skill)
TRIGGER = "mystyle"
# Exclusions belong INSIDE this positive anchor — krea-2/turbo/lora has no negative_prompt input.
STYLE_ANCHOR = (" -- drawn in <your medium> on <your surface>; <your style's character constants>; "
                "a full scene with background and action; not realistic; no visible tools, no hands")
SEG = [  # ~28-32 triples; each image/motion must depict ITS sentence's event
    ("First narration sentence.",
     "a scholar pointing at a big diagram on a chalkboard in a classroom",
     "The scholar taps the diagram and nods."),
    # ...
]
# -----------------------------------------

os.makedirs(f"{WORKDIR}/assets", exist_ok=True)

def img(i):
    p = f"{TRIGGER}, {SEG[i][1]}{STYLE_ANCHOR}"
    for a in range(3):
        try:
            r = fal_client.subscribe("fal-ai/krea-2/turbo/lora", arguments={
                "prompt": p, "loras": [{"path": LORA_URL, "scale": 1.0}],
                "image_size": {"width": 1920, "height": 1080}, "num_images": 1,
                "output_format": "jpeg", "seed": 900 + i})
            return (i, r["images"][0]["url"])
        except Exception:
            time.sleep(5 * (a + 1))
    return (i, None)

print(f"images x{len(SEG)}...", flush=True)
imgs = {}
with ThreadPoolExecutor(max_workers=5) as ex:
    for i, u in ex.map(img, range(len(SEG))):
        imgs[i] = u; print("img", i, "ok" if u else "FAIL", flush=True)

print("tts (single pass)...", flush=True)
text = " ".join(s[0] for s in SEG)
r = fal_client.subscribe("fal-ai/elevenlabs/tts/eleven-v3", arguments={
    "text": text, "voice": VOICE_ID, "stability": 0.5,
    "apply_text_normalization": "auto", "language_code": LANG_TTS, "timestamps": True})
aurl = r["audio"]["url"]
urllib.request.urlretrieve(aurl, f"{WORKDIR}/assets/narration_full.mp3")

print("stt...", flush=True)
stt = fal_client.subscribe("fal-ai/elevenlabs/speech-to-text/scribe-v2", arguments={
    "audio_url": aurl, "language_code": LANG_STT, "diarize": False, "tag_audio_events": False})
words = [w for w in stt.get("words", []) if w.get("type") == "word"]
audio_end = words[-1]["end"] if words else 0.0

wc = [len(s[0].split()) for s in SEG]
total, N = sum(wc), len(words)
bounds, cum = [], 0
for c in wc:
    cum += c
    bounds.append(min(N, max(1, round(cum / total * N))))
scenes, prev = [], 0.0
for i, idx in enumerate(bounds):
    end = words[idx - 1]["end"] if i < len(SEG) - 1 else audio_end
    end = max(end, prev + 1.0)
    scenes.append({"i": i, "narration": SEG[i][0], "motion": SEG[i][2], "image": imgs[i],
                   "start": round(prev, 2), "end": round(end, 2), "dur": round(end - prev, 2)})
    prev = end
json.dump(scenes, open(f"{WORKDIR}/scenes.json", "w"), indent=2, ensure_ascii=False)

def dl(s):
    if s["image"]:
        urllib.request.urlretrieve(s["image"], f"{WORKDIR}/assets/img{s['i']:02d}.jpg")
with ThreadPoolExecutor(max_workers=8) as ex:
    list(ex.map(dl, scenes))

print("audio_end", round(audio_end, 1), "s | scenes", len(scenes), flush=True)
for s in scenes:
    print(f"#{s['i']+1:2d} {s['start']:6.2f}-{s['end']:6.2f} ({s['dur']:4.1f}s) {s['narration'][:44]}")
print("DONE", flush=True)
```

## `gen_clips.py`

```python
"""Stage 2: animate each scene image — Veo 3.1 Lite primary, grok-imagine v1.5 fallback.

Motion = the scene's real (modest) action + stop-motion / no-pen / no-blink boilerplate.
Run with FAL_KEY in env:  nohup python3 gen_clips.py > clips.log 2>&1 &
Outputs: WORKDIR/vids/vidNN.mp4, WORKDIR/vid_model.json
"""
import json, math, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import fal_client

# ---------------- CONFIG ----------------
WORKDIR = "/tmp/myvideo"
# Adapt/append your style's fixed-feature clause (e.g. "the eyes stay exactly as drawn, no blinking"),
# or drop it for styles without fixed facial features:
BOILERPLATE = (" Animate with a choppy, stepped, jittery STOP-MOTION look (deliberately low frame rate, "
               "NOT smooth). Only the characters and scene elements themselves move, with a small modest "
               "amount of real movement. ABSOLUTELY NO pen, pencil, marker, crayon, paintbrush, hand, "
               "fingers or arm anywhere in the frame at any moment - nothing is drawing the picture.")
# -----------------------------------------

VEO = "fal-ai/veo3.1/lite/image-to-video"
GROK = "xai/grok-imagine-video/v1.5/image-to-video"
scenes = json.load(open(f"{WORKDIR}/scenes.json"))
os.makedirs(f"{WORKDIR}/vids", exist_ok=True)

def vdur(d):
    return "4s" if d <= 4.0 else ("6s" if d <= 6.0 else "8s")

def gen(s):
    i = s["i"]
    out = f"{WORKDIR}/vids/vid{i:02d}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        return (i, "cached")
    prompt = s["motion"] + BOILERPLATE
    for a in range(2):  # Veo first
        try:
            r = fal_client.subscribe(VEO, arguments={
                "image_url": s["image"], "prompt": prompt, "duration": vdur(s["dur"]),
                "aspect_ratio": "16:9", "resolution": "720p",
                "generate_audio": False, "auto_fix": True})
            url = (r.get("video") or {}).get("url") or r.get("url")
            urllib.request.urlretrieve(url, out)
            return (i, "veo")
        except Exception:
            time.sleep(5 * (a + 1))
    for a in range(3):  # grok fallback (permissive)
        try:
            r = fal_client.subscribe(GROK, arguments={
                "image_url": s["image"], "prompt": prompt,
                "duration": int(min(15, max(2, math.ceil(s["dur"])))), "resolution": "720p"})
            url = (r.get("video") or {}).get("url") or r.get("url")
            urllib.request.urlretrieve(url, out)
            return (i, "grok")
        except Exception:
            time.sleep(6 * (a + 1))
    return (i, None)

res, done = {}, 0
with ThreadPoolExecutor(max_workers=6) as ex:
    for i, m in ex.map(gen, scenes):
        res[i] = m; done += 1
        print(f"[{done}/{len(scenes)}] {i}:{m}", flush=True)
json.dump(res, open(f"{WORKDIR}/vid_model.json", "w"))
print("veo:", sum(1 for m in res.values() if m == "veo"),
      "grok:", sum(1 for m in res.values() if m == "grok"),
      "fail:", [i for i, m in res.items() if not m], flush=True)
print("DONE", flush=True)
```

## `assemble.py`

```python
"""Stage 3: assemble — trim clips to scene durations, stop-motion decimation, concat, mux narration.

Run after gen_clips.py:  python3 assemble.py
Outputs: WORKDIR/video_only.mp4, OUT (final with narration; music/SFX added by add_music_sfx.py)
"""
import json, os, subprocess

# ---------------- CONFIG ----------------
WORKDIR = "/tmp/myvideo"
OUT = os.path.expanduser("~/Downloads/myvideo.mp4")
STEP = 10   # stop-motion frame rate (8-12); frames are held to 30fps on encode
# -----------------------------------------

scenes = json.load(open(f"{WORKDIR}/scenes.json"))
os.makedirs(f"{WORKDIR}/segs", exist_ok=True)
VF = (f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
      f"fps={STEP},setsar=1,format=yuv420p")

def valid(p):
    return os.path.exists(p) and os.path.getsize(p) > 10000

parts = []
for s in scenes:
    i, dur = s["i"], s["dur"]
    vid = f"{WORKDIR}/vids/vid{i:02d}.mp4"
    img = f"{WORKDIR}/assets/img{i:02d}.jpg"
    out = f"{WORKDIR}/segs/seg{i:02d}.mp4"
    if valid(vid):
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", vid, "-t", f"{dur}", "-vf", VF,
               "-an", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19", out]
    else:  # Ken Burns fallback on the still (also stepped)
        fr = max(1, round(dur * STEP))
        kb = (f"scale=2600:-1,zoompan=z='min(zoom+0.0006,1.10)':d={fr}:"
              f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps={STEP},setsar=1,format=yuv420p")
        cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img, "-t", f"{dur}", "-vf", kb,
               "-an", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19", out]
        print("fallback ken-burns for scene", i)
    subprocess.run(cmd, check=True)
    parts.append(out)

open(f"{WORKDIR}/concat.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", f"{WORKDIR}/concat.txt", "-c:v", "libx264", "-preset", "medium",
                "-crf", "19", "-r", "30", "-pix_fmt", "yuv420p", f"{WORKDIR}/video_only.mp4"], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{WORKDIR}/video_only.mp4",
                "-i", f"{WORKDIR}/assets/narration_full.mp3",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=nk=1:nw=1", OUT], capture_output=True, text=True).stdout.strip()
print("FINAL", OUT, "dur", d)
```

## `add_music_sfx.py`

```python
"""Stage 4: background music + placed sound effects, mixed under the narration.

Music: instrumental bed at 0.11 gain (about -23 dB under narration) with fades.
SFX: 6-8 accents at the START timestamp of their matching scene, 0.4 gain.
Run after assemble.py:  python3 add_music_sfx.py
"""
import json, math, os, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
import fal_client

# ---------------- CONFIG ----------------
WORKDIR = "/tmp/myvideo"
OUT = os.path.expanduser("~/Downloads/myvideo_final.mp4")
MUSIC_PROMPT = ("Gentle cinematic instrumental underscore fitting the topic; understated, "
                "soft strings, subtle percussion, no vocals.")
SFX = [  # (scene_index, effect description, duration_s) — only genuinely fitting moments
    (5,  "an ominous mystical whoosh with a low drone", 2.5),
    (23, "an arrow whooshing then a sharp impact thud", 1.5),
    # ...
]
MUSIC_GAIN, SFX_GAIN = 0.11, 0.4
# -----------------------------------------

scenes = {s["i"]: s for s in json.load(open(f"{WORKDIR}/scenes.json"))}
VID = f"{WORKDIR}/video_only.mp4"
NAR = f"{WORKDIR}/assets/narration_full.mp3"
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=nk=1:nw=1", VID], capture_output=True, text=True).stdout.strip())
os.makedirs(f"{WORKDIR}/audio", exist_ok=True)

def music():
    r = fal_client.subscribe("fal-ai/elevenlabs/music", arguments={
        "prompt": MUSIC_PROMPT, "force_instrumental": True,
        "music_length_ms": int(math.ceil(dur) * 1000)})
    return r["audio"]["url"]

def sfx(idx, text, d):
    r = fal_client.subscribe("fal-ai/elevenlabs/sound-effects/v2", arguments={
        "text": text, "duration_seconds": d, "prompt_influence": 0.4})
    return (idx, r["audio"]["url"])

have = os.path.exists(f"{WORKDIR}/audio/music.mp3") and all(
    os.path.exists(f"{WORKDIR}/audio/sfx{i:02d}.mp3") for i, _, _ in SFX)
if not have:
    print("generating music + sfx...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        fm = ex.submit(music)
        futs = [ex.submit(sfx, i, t, d) for i, t, d in SFX]
        urllib.request.urlretrieve(fm.result(), f"{WORKDIR}/audio/music.mp3")
        for f in futs:
            idx, u = f.result()
            urllib.request.urlretrieve(u, f"{WORKDIR}/audio/sfx{idx:02d}.mp3")
else:
    print("reusing existing music+sfx", flush=True)

# ffmpeg index offset: video=0, narration=[1:a], music=[2:a], SFX from [3:a]
inputs = ["-i", NAR, "-i", f"{WORKDIR}/audio/music.mp3"]
fc = ["[1:a]volume=1.0[n]",
      f"[2:a]volume={MUSIC_GAIN},afade=t=in:st=0:d=2,afade=t=out:st={dur-3:.2f}:d=3[m]"]
labels, k = ["[n]", "[m]"], 3
for idx, _, _ in SFX:
    ms = int(round(scenes[idx]["start"] * 1000))
    inputs += ["-i", f"{WORKDIR}/audio/sfx{idx:02d}.mp3"]
    fc.append(f"[{k}:a]adelay={ms}|{ms},volume={SFX_GAIN}[s{idx}]")
    labels.append(f"[s{idx}]")
    k += 1
fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first[mixed]")
fc.append("[mixed]alimiter=limit=0.95[aout]")

subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VID] + inputs +
               ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("FINAL:", OUT)
# QA: mix mean should be close to narration-alone mean; max ~ -0.1 dB (no clipping)
subprocess.run(["ffmpeg", "-hide_banner", "-i", OUT, "-af", "volumedetect", "-f", "null", "-"])
```

