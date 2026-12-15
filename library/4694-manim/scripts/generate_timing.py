#!/usr/bin/env python3
"""
generate_timing.py - Universal Audio Concatenation & Faster-Whisper Alignment CLI.
Combines scene narration WAVs into a master narration track and extracts word-level timestamps
for timestamp-locked Manim animations.

Usage:
    python3 generate_timing.py --audio-dir projects/<slug>/audio
    python3 generate_timing.py -s scenes.json -d projects/<slug>/audio -o timing.json
"""

import os
import sys
import json
import argparse
import subprocess
from pathlib import Path

def run_alignment(audio_dir, scenes_file=None, master_wav=None, output_json=None, model_size="base", device="cpu", compute_type="int8"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Error: faster_whisper is not installed. Please install it with 'pip install faster-whisper'.", file=sys.stderr)
        sys.exit(1)

    audio_path = Path(audio_dir).resolve()
    scenes_path = Path(scenes_file).resolve() if scenes_file else audio_path / "scenes.json"
    master_path = Path(master_wav).resolve() if master_wav else audio_path / "master_narration.wav"
    output_path = Path(output_json).resolve() if output_json else audio_path / "timing.json"

    if not scenes_path.exists():
        raise FileNotFoundError(f"Scenes JSON not found: {scenes_path}")

    with open(scenes_path, "r", encoding="utf-8") as f:
        scenes = json.load(f)

    # 1. Build FFmpeg concat list
    concat_list = audio_path / "concat_list.txt"
    scene_files = []
    with open(concat_list, "w", encoding="utf-8") as f:
        for sc in scenes:
            scene_id = sc["id"]
            wav_file = audio_path / f"{scene_id}_narration.wav"
            if not wav_file.exists():
                raise FileNotFoundError(f"Missing audio file: {wav_file}")
            scene_files.append(wav_file)
            f.write(f"file '{wav_file.name}'\n")

    # 2. Concat into master_narration.wav
    print(f"Concatenating {len(scene_files)} scenes into {master_path.name}...")
    cmd_concat = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c:a", "pcm_s16le", "-ar", "24000", str(master_path)
    ]
    subprocess.run(cmd_concat, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    concat_list.unlink(missing_ok=True)

    # Calculate exact scene boundaries
    scene_boundaries = []
    current_time = 0.0
    for wav_file in scene_files:
        probe = subprocess.check_output([
            "ffprobe", "-i", str(wav_file),
            "-show_entries", "format=duration",
            "-v", "quiet", "-of", "csv=p=0"
        ]).decode().strip()
        dur = float(probe)
        scene_boundaries.append({
            "scene_file": wav_file.name,
            "start": round(current_time, 3),
            "end": round(current_time + dur, 3),
            "duration": round(dur, 3)
        })
        current_time += dur

    print(f"Master audio total duration: {current_time:.2f} seconds.")

    # 3. Transcribe with Faster-Whisper
    print(f"Transcribing with Faster-Whisper ({model_size}) for word-level timestamps...")
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments, info = model.transcribe(str(master_path), word_timestamps=True)

    words_data = []
    segments_data = []
    for segment in segments:
        seg_entry = {
            "start": round(segment.start, 3),
            "end": round(segment.end, 3),
            "text": segment.text.strip(),
            "words": []
        }
        if segment.words:
            for w in segment.words:
                w_dict = {
                    "word": w.word.strip(),
                    "start": round(w.start, 3),
                    "end": round(w.end, 3),
                    "probability": round(w.probability, 3)
                }
                words_data.append(w_dict)
                seg_entry["words"].append(w_dict)
        segments_data.append(seg_entry)

    # 4. Save timing.json
    output_timing = {
        "master_audio": str(master_path),
        "total_duration": round(current_time, 3),
        "scene_boundaries": scene_boundaries,
        "segments": segments_data,
        "all_words": words_data
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_timing, f, indent=2)

    print(f"✓ Alignment complete! Saved to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Universal Audio Concat & Faster-Whisper Alignment CLI")
    parser.add_argument("-d", "--audio-dir", required=True, help="Path to project audio directory")
    parser.add_argument("-s", "--scenes", help="Path to scenes.json (default: <audio-dir>/scenes.json)")
    parser.add_argument("-m", "--master-audio", help="Path for output master audio (default: <audio-dir>/master_narration.wav)")
    parser.add_argument("-o", "--output", help="Path for output timing.json (default: <audio-dir>/timing.json)")
    parser.add_argument("--model", default="base", help="Faster-Whisper model size (default: base)")
    parser.add_argument("--device", default="cpu", help="Device for Whisper inference (default: cpu)")
    parser.add_argument("--compute-type", default="int8", help="Compute type for Whisper (default: int8)")
    args = parser.parse_args()

    run_alignment(
        audio_dir=args.audio_dir,
        scenes_file=args.scenes,
        master_wav=args.master_audio,
        output_json=args.output,
        model_size=args.model,
        device=args.device,
        compute_type=args.compute_type
    )

if __name__ == "__main__":
    main()

