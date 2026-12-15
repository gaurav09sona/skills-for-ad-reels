import hashlib
"""Generate ElevenLabs voiceover + manifest + ready-to-paste HTML timings for Sketchbook Stick-Man Explainer.

Usage:
  python generate_elevenlabs_vo.py "learning-videos/<project-slug>"

Reads `<project-slug>/script.json` if present (otherwise uses the default CH-100 lines).
Zero third-party pip dependencies required (uses Python stdlib `wave` + `array` and `ffmpeg`).
"""

import array
import json
import os
import subprocess
import sys
import urllib.request
import wave

SR = 44100
VOICE_ID = "onwK4e9ZLuTAKqWW03F9"  # Daniel (authoritative documentary narrator)
MODEL_ID = "eleven_multilingual_v2"
VO_START = 0.45
LINE_GAP = 0.35
TAIL = 2.25
PEAK_TARGET_DBFS = -1.5

REPO = r"D:\PERSONAL PROJECT\IR-study-companion"
DEFAULT_PROJ = os.path.join(REPO, "learning-videos", "hyperframes-stickman-explainer")

DEFAULT_LINES = [
    ("S1", "In 1951, six European war enemies signed away control over coal and steel, the very weapons of invasion."),
    ("S1", "Why would any sovereign nation willingly surrender its own veto?"),
    ("S2", "International Relations divides regionalism into two rival architectures."),
    ("S2", "Intergovernmental cooperation, like ASEAN, preserves one hundred percent state sovereignty, but a single national veto freezes action."),
    ("S2", "Supranational integration, led by the European Union, pools sovereignty into binding courts that override national parliaments."),
    ("S3", "Ernst Haas called the engine neofunctional spillover: integrating one technical sector forces states to integrate currencies and borders next."),
    ("S3", "Economist Jacob Viner showed why: zero internal tariffs create booming regional trade, while common external walls lock outsiders out."),
    ("S4", "Today, twenty-first century power is no longer governed by one global body, but contested across competing regional fortresses."),
]


def load_api_key() -> str:
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    for env_path in [
        os.path.join(REPO, ".env"),
        r"C:\Users\xiyeo\AppData\Local\hermes\profiles\social-media-analyst\.env",
        r"D:\Hermes\profiles\social-media-analyst\.env",
        r"D:\Hermes\.env",
    ]:
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("ELEVENLABS_API_KEY="):
                        val = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
    return ""


def synthesize_line(idx: int, text: str, api_key: str, cache_dir: str) -> str:
    os.makedirs(cache_dir, exist_ok=True)
    h = hashlib.sha256(f"{VOICE_ID}:{MODEL_ID}:{text.strip()}".encode("utf-8")).hexdigest()[:12]  # content-hash cache (never index-only)
    mp3_path = os.path.join(cache_dir, f"line_{h}_{VOICE_ID}.mp3")
    wav_path = os.path.join(cache_dir, f"line_{h}_{VOICE_ID}.wav")

    if not os.path.exists(mp3_path) or os.path.getsize(mp3_path) < 1000:
        print(f"[ElevenLabs] Synthesizing line {idx}: {text[:55]}...")
        env = os.environ.copy()
        if api_key:
            env["ELEVENLABS_API_KEY"] = api_key
        cmd = [
            "elevenlabs.cmd" if os.name == "nt" else "elevenlabs",
            "text-to-speech",
            "convert",
            "--voice-id",
            VOICE_ID,
            "--model-id",
            MODEL_ID,
            "--text",
            text,
            "--output",
            mp3_path,
        ]
        res = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if res.returncode != 0 or not os.path.exists(mp3_path) or os.path.getsize(mp3_path) < 1000:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128"
            payload = json.dumps(
                {
                    "text": text,
                    "model_id": MODEL_ID,
                    "voice_settings": {
                        "stability": 0.55,
                        "similarity_boost": 0.78,
                        "style": 0.15,
                        "use_speaker_boost": True,
                    },
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "audio/mpeg",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                with open(mp3_path, "wb") as out_f:
                    out_f.write(resp.read())

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            mp3_path,
            "-af",
            "silenceremove=start_periods=1:start_silence=0.03:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,areverse",
            "-ar",
            str(SR),
            "-ac",
            "1",
            "-sample_fmt",
            "s16",
            wav_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return wav_path


def read_wav_s16(path: str) -> array.array:
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    return samples


def write_wav_s16(path: str, samples: array.array) -> None:
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(samples.tobytes())


def load_lines(proj_dir: str):
    script_json = os.path.join(proj_dir, "script.json")
    if os.path.exists(script_json):
        with open(script_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [(item["scene"], item["text"]) for item in data]
    return DEFAULT_LINES


def main():
    proj_dir = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PROJ
    if not os.path.isabs(proj_dir):
        proj_dir = os.path.abspath(proj_dir)
    audio_dir = os.path.join(proj_dir, "audio")
    cache_dir = os.path.join(audio_dir, "el_cache")
    os.makedirs(audio_dir, exist_ok=True)

    lines = load_lines(proj_dir)
    api_key = load_api_key()

    segments = []
    manifest_lines = []
    cursor = VO_START

    for idx, (scene, text) in enumerate(lines):
        wav_path = synthesize_line(idx, text, api_key, cache_dir)
        samples = read_wav_s16(wav_path)
        peak = max((abs(x) for x in samples), default=0)
        if peak > 0:
            scale = (32767.0 * 0.82) / peak
            samples = array.array("h", (max(-32768, min(32767, int(x * scale))) for x in samples))
        dur = round(len(samples) / SR, 3)
        start_sec = round(cursor, 3)
        end_sec = round(start_sec + dur, 3)
        manifest_lines.append(
            {
                "index": idx,
                "scene": scene,
                "text": text,
                "startSec": start_sec,
                "endSec": end_sec,
                "duration": dur,
            }
        )
        segments.append((start_sec, samples))
        cursor = end_sec + LINE_GAP

    total_sec = round(cursor - LINE_GAP + TAIL, 2)
    total_samples = int(total_sec * SR)
    master = array.array("h", [0] * total_samples)

    for start_sec, samples in segments:
        pos = int(start_sec * SR)
        end = min(total_samples, pos + len(samples))
        master[pos:end] = samples[: end - pos]

    target_amp = 32767.0 * (10 ** (PEAK_TARGET_DBFS / 20.0))
    peak = max((abs(x) for x in master), default=0)
    if peak > 0:
        scale = target_amp / peak
        master = array.array("h", (max(-32768, min(32767, int(x * scale))) for x in master))

    wav_out = os.path.join(audio_dir, "voiceover.wav")
    mp3_out = os.path.join(audio_dir, "voiceover.mp3")
    write_wav_s16(wav_out, master)
    subprocess.run(
        ["ffmpeg", "-y", "-i", wav_out, "-codec:a", "libmp3lame", "-b:a", "192k", mp3_out],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    os.remove(wav_out)

    # Dynamically discover all scenes in order (supports 4 scenes for 1-min pilot OR 12-16 scenes for 5-6 min chapter video)
    scene_order = []
    for m in manifest_lines:
        if m["scene"] not in scene_order:
            scene_order.append(m["scene"])

    scene_bounds = {}
    prev_end = 0.0
    for idx_s, s_name in enumerate(scene_order):
        s_lines = [m for m in manifest_lines if m["scene"] == s_name]
        if not s_lines:
            continue
        if idx_s < len(scene_order) - 1:
            next_lines = [m for m in manifest_lines if m["scene"] == scene_order[idx_s + 1]]
            if next_lines:
                s_end = round((s_lines[-1]["endSec"] + next_lines[0]["startSec"]) / 2, 2)
            else:
                s_end = total_sec
        else:
            s_end = total_sec
        scene_bounds[s_name] = [round(prev_end, 2), round(s_end, 2)]
        prev_end = s_end

    manifest = {
        "totalSec": total_sec,
        "provider": "elevenlabs",
        "voiceId": VOICE_ID,
        "modelId": MODEL_ID,
        "sceneCount": len(scene_order),
        "sceneBoundaries": scene_bounds,
        "lines": manifest_lines,
    }
    manifest_path = os.path.join(audio_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"\n=== GENERATED VOICEOVER: {mp3_out} (totalSec={total_sec}s, scenes={len(scene_order)}) ===")
    print("\n=== COPY-PASTE THESE EXACT ATTRIBUTES INTO index.html ===")
    print(f'Root / Audio / bg-stage: data-start="0" data-duration="{total_sec}"')
    snap_times = []
    for idx_s, s_name in enumerate(scene_order, start=1):
        if s_name in scene_bounds:
            st, en = scene_bounds[s_name]
            dur = round(en - st, 2)
            snap_t = round(max(st + 0.5, en - 1.5), 1)
            snap_times.append(str(snap_t))
            print(f'<section id="scene-{idx_s}" class="clip" data-start="{st}" data-duration="{dur}" data-track-index="1">')
    print(f'\nRecommended snapshot command:\nnpx hyperframes snapshot "{proj_dir}" --at "{",".join(snap_times)}" --no-end -o "<output-dir>"')
    print("\n=== COPY-PASTE THESE EXACT CAPTION CLIPS INTO index.html ===")
    for m in manifest_lines:
        idx = m["index"]
        st = round(m["startSec"], 2)
        dur = round(m["duration"], 2)
        txt = m["text"]
        print(
            f'      <div id="cap-{idx}" class="clip caption-clip" data-start="{st}" data-duration="{dur}" data-track-index="3" data-layout-allow-caption-zone="true">\n'
            f'        <div class="caption-pill"><p class="caption-text">{txt}</p></div>\n'
            f'      </div>'
        )


if __name__ == "__main__":
    main()
