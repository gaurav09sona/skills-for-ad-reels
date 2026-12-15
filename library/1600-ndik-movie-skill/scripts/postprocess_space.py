import os
import math
import wave
import struct
import random
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

import sys
SCRATCH = os.environ.get("NDIK_WORK_DIR", os.path.abspath("./build_ndik"))
for i, arg in enumerate(sys.argv):
    if arg == "--work-dir" and i + 1 < len(sys.argv):
        SCRATCH = os.path.abspath(sys.argv[i + 1])
FRAMES_DIR = os.path.join(SCRATCH, "frames_v2")
OUT_FRAMES_DIR = os.path.join(SCRATCH, "frames_sub_v2")
os.makedirs(OUT_FRAMES_DIR, exist_ok=True)

# 1. Generate procedural sound effects (flush whoosh, space spray hiss, crystal chime) + warm space synth pad
sr = 44100
dur = 10.0
total_samples = int(sr * dur)
sfx = [0.0] * total_samples
random.seed(99)

# Low space ambient hum + gentle chord (C3 + G3 + D4)
for i in range(total_samples):
    t = i / sr
    pad = (
        0.04 * math.sin(2 * math.pi * 130.81 * t) +
        0.03 * math.sin(2 * math.pi * 196.00 * t) +
        0.02 * math.sin(2 * math.pi * 293.66 * t)
    )
    sfx[i] += pad

# Flush sound at t = 1.4s to 2.8s (frame 34..68)
for i in range(int(1.4 * sr), int(2.8 * sr)):
    t = (i - 1.4 * sr) / (1.4 * sr)
    env = math.sin(math.pi * t)
    freq = 280 - 180 * t
    noise = (random.random() * 2 - 1) * 0.18
    swirl_tone = math.sin(2 * math.pi * freq * (i / sr)) * 0.12
    sfx[i] += env * (noise + swirl_tone)

# Space nozzle jet hiss at t = 3.3s to 6.8s (frame 79..163)
for i in range(int(3.3 * sr), int(6.8 * sr)):
    t = (i - 3.3 * sr) / (3.5 * sr)
    env = math.sin(math.pi * t)
    noise = (random.random() * 2 - 1) * 0.14
    sfx[i] += env * noise

# Sparkling crystal chimes at t = 7.3s to 9.8s (frame 175..235)
chime_notes = [1046.5, 1318.5, 1567.98, 2093.0, 2637.0, 1760.0, 2349.3]
for idx, note in enumerate(chime_notes):
    start_t = 7.35 + idx * 0.30
    start_idx = int(start_t * sr)
    end_idx = min(total_samples, start_idx + int(0.8 * sr))
    for i in range(start_idx, end_idx):
        dt = (i - start_idx) / sr
        env = math.exp(-5.0 * dt)
        sfx[i] += 0.11 * env * math.sin(2 * math.pi * note * dt)

sfx_path = os.path.join(SCRATCH, "sfx.wav")
with wave.open(sfx_path, "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    data = bytearray()
    for val in sfx:
        clamped = max(-0.95, min(0.95, val))
        data.extend(struct.pack("<h", int(clamped * 32767)))
    wf.writeframes(bytes(data))

# 2. Subtitle timeline (1-2 words centered, YouTube Shorts style, synced with Google TTS)
subtitles = [
    (0.10, 0.70, "Jika kamu"),
    (0.70, 1.35, "menyiram"),
    (1.35, 1.95, "TOILET", (255, 225, 65)),
    (1.95, 2.45, "di pesawat"),
    (2.45, 3.10, "luar angkasa,"),
    (3.20, 3.85, "airnya TIDAK", (255, 110, 95)),
    (3.85, 4.45, "jatuh ke"),
    (4.45, 5.00, "pipa,"),
    (5.00, 5.75, "tapi langsung"),
    (5.75, 6.45, "MENYEMBUR", (100, 225, 255)),
    (6.45, 7.30, "ke ruang hampa"),
    (7.40, 8.15, "dan MEMBEKU", (135, 240, 255)),
    (8.15, 8.85, "jadi ribuan"),
    (8.85, 9.40, "BINTANG", (255, 235, 80)),
    (9.40, 9.95, "PALSU!", (255, 235, 80)),
]

# Find bold font
font_candidates = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]
font_path = next((f for f in font_candidates if os.path.exists(f)), None)

def get_sub(t):
    for item in subtitles:
        t0, t1, txt = item[0], item[1], item[2]
        col = item[3] if len(item) > 3 else (255, 255, 255)
        if t0 <= t < t1:
            # Pop animation scale factor at the beginning of each word
            pop = min(1.0, (t - t0) / 0.08)
            return txt, col, pop
    return None, None, 1.0

for f in range(1, 241):
    in_file = os.path.join(FRAMES_DIR, f"frame_{f:04d}.png")
    out_file = os.path.join(OUT_FRAMES_DIR, f"frame_{f:04d}.png")
    base_rgb = Image.open(in_file).convert("RGB")
    # Add cinematic bloom/glow on bright emissive pixels (stars, ice crystals, sun, cabin lights)
    bright = base_rgb.point(lambda p: max(0, (p - 190) * 3))
    bloom = bright.filter(ImageFilter.GaussianBlur(radius=9))
    img = ImageChops.screen(base_rgb, bloom).convert("RGBA")
    t = (f - 1) / 24.0
    txt, col, pop = get_sub(t)
    if txt:
        draw = ImageDraw.Draw(img)
        base_size = 46
        fsize = max(28, int(base_size * (0.85 + 0.15 * pop)))
        font = ImageFont.truetype(font_path, fsize) if font_path else ImageFont.load_default()
        bbox = draw.textbbox((0, 0), txt, font=font, stroke_width=5)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (540 - tw) // 2
        y = 665 - th // 2
        # Soft drop shadow
        draw.text((x + 3, y + 4), txt, font=font, fill=(0, 0, 0, 200), stroke_width=5, stroke_fill=(0, 0, 0, 200))
        # Main text with thick black outline
        draw.text((x, y), txt, font=font, fill=(*col, 255), stroke_width=4, stroke_fill=(15, 15, 22, 255))
    img.convert("RGB").save(out_file, quality=95)

# 3. Combine video frames + Google TTS voiceover + procedural SFX into final MP4
final_mp4 = os.path.join(SCRATCH, "stickman_space_toilet_10s.mp4")
cmd = [
    "ffmpeg", "-y",
    "-framerate", "24",
    "-i", os.path.join(OUT_FRAMES_DIR, "frame_%04d.png"),
    "-i", os.path.join(SCRATCH, "narration_10s.wav"),
    "-i", sfx_path,
    "-filter_complex", "[1:a]volume=1.35[vo];[2:a]volume=0.85[fx];[vo][fx]amix=inputs=2:duration=first:normalize=0[aout]",
    "-map", "0:v", "-map", "[aout]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
    "-c:a", "aac", "-b:a", "192k",
    "-shortest",
    final_mp4
]
subprocess.run(cmd, check=True)
print("FINAL_VIDEO_READY:", final_mp4)
