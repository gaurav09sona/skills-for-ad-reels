import subprocess
import json
import sys
import os
from faster_whisper import WhisperModel

if len(sys.argv) < 2:
    print("Usage: python transcribe.py <video_path>")
    sys.exit(1)

video_path = sys.argv[1]

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

audio_path = os.path.join(OUTPUT_DIR, "temp_audio.wav")
transcript_path = os.path.join(OUTPUT_DIR, "transcript.json")

print("[INFO] Extracting audio...")

subprocess.run([
    "ffmpeg",
    "-i", video_path,
    "-ar", "16000",
    "-ac", "1",
    audio_path,
    "-y"
], check=True)

print("[INFO] Loading Faster-Whisper model...")

model = WhisperModel(
    "medium",
    compute_type="float16"
)

print("[INFO] Transcribing audio...")

segments, info = model.transcribe(
    audio_path,
    beam_size=5,
    vad_filter=True,
    word_timestamps=True
)

results = []

for segment in segments:
    results.append({
        "start": round(segment.start, 2),
        "end": round(segment.end, 2),
        "text": segment.text.strip()
    })

with open(transcript_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"[DONE] Transcript saved to {transcript_path}")