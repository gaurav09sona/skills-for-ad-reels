import os
import math
import wave
import struct
import random
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

import sys
SCRATCH = os.environ.get("NDIK_WORK_DIR", os.path.abspath("./build_ndik"))
OUT_MP4 = os.path.join(SCRATCH, "stickman_horror_12s.mp4")
for i, arg in enumerate(sys.argv):
    if arg == "--work-dir" and i + 1 < len(sys.argv):
        SCRATCH = os.path.abspath(sys.argv[i + 1])
    elif arg == "--output" and i + 1 < len(sys.argv):
        OUT_MP4 = os.path.abspath(sys.argv[i + 1])
FRAMES_DIR = os.path.join(SCRATCH, "frames_horror")
OUT_FRAMES_DIR = os.path.join(SCRATCH, "frames_horror_sub")
os.makedirs(OUT_FRAMES_DIR, exist_ok=True)

# 1. Generate Procedural Horror Soundscape (12.0s)
sr = 44100
dur = 12.0
total_samples = int(sr * dur)
sfx = [0.0] * total_samples
random.seed(666)

# Eerie sub-bass drone (55 Hz + dissonant tritone 77.78 Hz + slow metallic modulation)
for i in range(total_samples):
    t = i / sr
    mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.4 * t)
    drone = (
        0.07 * math.sin(2 * math.pi * 55.0 * t) +
        0.04 * mod * math.sin(2 * math.pi * 77.78 * t) +
        0.025 * math.sin(2 * math.pi * 116.54 * t)
    )
    sfx[i] += drone

# 3 Heavy Metallic Door Knocks at frames 65 (2.71s), 85 (3.54s), 105 (4.38s)
for kt in [2.71, 3.54, 4.38]:
    start_idx = int(kt * sr)
    for j in range(int(0.28 * sr)):
        if start_idx + j < total_samples:
            dt = j / sr
            env = math.exp(-18.0 * dt)
            # Low thud punch (85->40Hz) + woody/metallic knock transient
            thud = 0.48 * env * math.sin(2 * math.pi * (85 - 120 * dt) * dt)
            transient = 0.25 * math.exp(-45.0 * dt) * (random.random() * 2 - 1)
            sfx[start_idx + j] += thud + transient

# Accelerating Heartbeat from t = 5.5s to 9.5s
beat_times = [5.6, 6.3, 6.95, 7.55, 8.1, 8.6, 9.05, 9.45]
for bt in beat_times:
    for offset, amp in [(0.0, 0.25), (0.14, 0.18)]:
        b_idx = int((bt + offset) * sr)
        for j in range(int(0.12 * sr)):
            if b_idx + j < total_samples:
                dt = j / sr
                env = math.sin(math.pi * (dt / 0.12))
                sfx[b_idx + j] += amp * env * math.sin(2 * math.pi * 52.0 * dt)

# JUMPSCARE STINGER VIOLIN/SYNTH SHRIEK at frame 232 (t = 9.66s to 11.6s)
js_start = int(9.66 * sr)
for j in range(int(1.95 * sr)):
    if js_start + j < total_samples:
        dt = j / sr
        env = math.exp(-1.8 * dt)
        # Dissonant horror cluster (D#5 + E5 + A#5 + sub boom)
        shriek = (
            0.16 * math.sin(2 * math.pi * 622.25 * dt) +
            0.16 * math.sin(2 * math.pi * 659.25 * dt) +
            0.14 * math.sin(2 * math.pi * 932.33 * dt) +
            0.28 * math.exp(-6.0 * dt) * math.sin(2 * math.pi * 48.0 * dt) +
            0.10 * math.exp(-10.0 * dt) * (random.random() * 2 - 1)
        )
        sfx[js_start + j] += env * shriek

sfx_path = os.path.join(SCRATCH, "horror_sfx.wav")
with wave.open(sfx_path, "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    data = bytearray()
    for val in sfx:
        clamped = max(-0.95, min(0.95, val))
        data.extend(struct.pack("<h", int(clamped * 32767)))
    wf.writeframes(bytes(data))

# 2. Subtitles synced to the 12.0s Google TTS horror narration
subtitles = [
    (0.10, 0.75, "Saat jaga malam"),
    (0.75, 1.45, "SENDIRIAN,", (255, 220, 75)),
    (1.45, 2.25, "jangan pernah"),
    (2.25, 3.10, "mengetuk balik", (255, 95, 85)),
    (3.10, 3.85, "jika pintu"),
    (3.85, 4.55, "lorong diketuk"),
    (4.55, 5.65, "TIGA KALI.", (255, 65, 55)),
    (5.90, 6.60, "Karena saat"),
    (6.60, 7.35, "kamu MENGINTIP", (130, 225, 255)),
    (7.35, 8.25, "dari kaca,"),
    (8.50, 9.25, "sosok di luar"),
    (9.25, 9.95, "sana sedang"),
    (9.95, 10.60, "MEMAKAI", (255, 60, 50)),
    (10.60, 11.80, "WAJAHMU SENDIRI!", (255, 45, 45)),
]

font_candidates = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
font_path = next((f for f in font_candidates if os.path.exists(f)), None)

def get_sub(t):
    for item in subtitles:
        t0, t1, txt = item[0], item[1], item[2]
        col = item[3] if len(item) > 3 else (255, 255, 255)
        if t0 <= t < t1:
            pop = min(1.0, (t - t0) / 0.08)
            return txt, col, pop
    return None, None, 1.0

for f in range(1, 289):
    in_file = os.path.join(FRAMES_DIR, f"frame_{f:04d}.png")
    out_file = os.path.join(OUT_FRAMES_DIR, f"frame_{f:04d}.png")
    base_rgb = Image.open(in_file).convert("RGB")
    # Eerie bloom on emergency lights & glowing eyes
    bright = base_rgb.point(lambda p: max(0, (p - 185) * 3))
    bloom = bright.filter(ImageFilter.GaussianBlur(radius=9))
    img = ImageChops.screen(base_rgb, bloom).convert("RGBA")

    t = (f - 1) / 24.0
    txt, col, pop = get_sub(t)
    if txt:
        draw = ImageDraw.Draw(img)
        base_size = 42 if len(txt) > 13 else 46
        fsize = max(26, int(base_size * (0.85 + 0.15 * pop)))
        font = ImageFont.truetype(font_path, fsize) if font_path else ImageFont.load_default()
        bbox = draw.textbbox((0, 0), txt, font=font, stroke_width=5)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (540 - tw) // 2
        y = 700 - th // 2
        # Slight jitter on final jumpscare text!
        if t >= 9.95:
            x += random.randint(-4, 4)
            y += random.randint(-4, 4)
        draw.text((x + 3, y + 4), txt, font=font, fill=(0, 0, 0, 220), stroke_width=5, stroke_fill=(0, 0, 0, 220))
        draw.text((x, y), txt, font=font, fill=(*col, 255), stroke_width=4, stroke_fill=(12, 12, 16, 255))
    img.convert("RGB").save(out_file, quality=95)

final_mp4 = OUT_MP4
cmd = [
    "ffmpeg", "-y",
    "-framerate", "24",
    "-i", os.path.join(OUT_FRAMES_DIR, "frame_%04d.png"),
    "-i", os.path.join(SCRATCH, "horror_narration_12s.wav"),
    "-i", sfx_path,
    "-filter_complex", "[1:a]volume=1.40[vo];[2:a]volume=0.95[fx];[vo][fx]amix=inputs=2:duration=first:normalize=0[aout]",
    "-map", "0:v", "-map", "[aout]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
    "-c:a", "aac", "-b:a", "192k",
    "-shortest",
    final_mp4
]
subprocess.run(cmd, check=True)
print("HORROR_VIDEO_READY:", final_mp4)
