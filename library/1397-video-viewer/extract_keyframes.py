import cv2
import os
import sys
import json

if len(sys.argv) < 2:
    print("Usage: python extract_keyframes.py <video_path>")
    sys.exit(1)

video_path = sys.argv[1]

OUTPUT_DIR = "outputs"
FRAME_DIR = os.path.join(OUTPUT_DIR, "keyframes")

os.makedirs(FRAME_DIR, exist_ok=True)

cap = cv2.VideoCapture(video_path)

fps = cap.get(cv2.CAP_PROP_FPS)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

duration = frame_count / fps

print(f"[INFO] Video duration: {duration:.2f}s")

interval_seconds = 2

frames_metadata = []

current_time = 0
frame_index = 0

while current_time < duration:
    cap.set(cv2.CAP_PROP_POS_MSEC, current_time * 1000)

    success, frame = cap.read()

    if success:
        frame_filename = f"frame_{frame_index:04d}.jpg"
        frame_path = os.path.join(FRAME_DIR, frame_filename)

        cv2.imwrite(frame_path, frame)

        frames_metadata.append({
            "timestamp": round(current_time, 2),
            "frame_path": frame_path
        })

        print(f"[FRAME] {frame_filename} @ {current_time:.2f}s")

        frame_index += 1

    current_time += interval_seconds

cap.release()

metadata_path = os.path.join(OUTPUT_DIR, "keyframes.json")

with open(metadata_path, "w", encoding="utf-8") as f:
    json.dump(frames_metadata, f, indent=2)

print(f"[DONE] Keyframes saved to {FRAME_DIR}")