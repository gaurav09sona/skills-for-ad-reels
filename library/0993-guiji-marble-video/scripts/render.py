import argparse
import json
import math
import os
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path


FPS = 24
SCENE_SCRIPT = Path(__file__).with_name("build_scene.py")


def blender_path(explicit):
    binary = shutil.which(explicit or "blender")
    if binary:
        return binary
    if not explicit and os.name == "nt":
        root = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Blender Foundation"
        installs = sorted(root.glob("Blender */blender.exe"), reverse=True)
        if installs:
            return str(installs[0])
    raise ValueError("Blender executable not found. Set --blender to its path.")


def analyze(audio, duration):
    import librosa
    import numpy as np

    # Onset settings from MelodyViz (blueleafdi2/MelodyViz).
    samples, rate = librosa.load(audio, sr=22050, mono=True)
    strength = librosa.onset.onset_strength(y=samples, sr=rate, hop_length=512, aggregate=np.median)
    onsets = librosa.onset.onset_detect(
        onset_envelope=strength, sr=rate, hop_length=512, units="time", backtrack=True,
        pre_max=3, post_max=3, pre_avg=3, post_avg=5, delta=0.07, wait=2,
    )
    hits = []
    for onset in onsets:
        t = float(onset)
        if t < duration - 0.08 and (not hits or t - hits[-1] >= 0.24):
            hits.append(t)
    if not hits:
        raise ValueError("No usable attacks detected. Try a clip with more distinct beats.")
    return hits


def render(args):
    blender = blender_path(args.blender)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("FFmpeg must be available on PATH.")
    output = args.output.resolve()
    if output.exists():
        raise ValueError(f"Output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="marble-video-", dir=output.parent) as temp:
        folder = Path(temp)
        audio = folder / "clip.wav"
        subprocess.run([
            ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", str(args.start),
            "-i", str(args.audio.resolve()), "-t", str(args.seconds),
            "-map", "0:a:0", "-c:a", "pcm_s16le", str(audio),
        ], check=True)
        with wave.open(str(audio), "rb") as wav:
            frames = wav.getnframes() * FPS // wav.getframerate()
        duration = frames / FPS
        if duration < 0.5:
            raise ValueError("Selected audio contains less than half a second.")
        hits = analyze(audio, duration)
        (folder / "timing.json").write_text(json.dumps({"fps": FPS, "frames": frames, "hits": hits}), encoding="utf-8")
        print(f"{duration:.2f}s | {len(hits)} visible strikes", flush=True)

        command = [blender, "--background", "--factory-startup", "--python-exit-code", "1",
                   "--python", str(SCENE_SCRIPT)]
        if args.preview:
            command.extend(["--", "preview"])
        log = folder / "blender.log"
        with log.open("wb") as stream:
            result = subprocess.run(command, cwd=folder, stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(log.read_text(encoding="utf-8", errors="replace")[-4500:])

        if args.preview:
            artifact = folder / "preview.png"
        else:
            artifact = folder / "video.mp4"
            subprocess.run([
                ffmpeg, "-hide_banner", "-loglevel", "error", "-framerate", str(FPS),
                "-start_number", "0", "-i", str(folder / "frame_%04d.png"), "-i", str(audio),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(duration),
                "-movflags", "+faststart", str(artifact),
            ], check=True)
        os.link(artifact, output)
    print(output)


def main():
    parser = argparse.ArgumentParser(description="Render a vertical marble run synced to an audio clip.")
    parser.add_argument("audio", type=Path, help="Local audio or video with a soundtrack")
    parser.add_argument("output", type=Path, help="New .mp4 path, or .png with --preview")
    parser.add_argument("--start", type=float, default=0, help="Start time in seconds (default 0)")
    parser.add_argument("--seconds", type=float, default=20, help="Requested duration in seconds (default 20)")
    parser.add_argument("--blender", help="Path to Blender 5.2")
    parser.add_argument("--preview", action="store_true", help="Render a still at the first impact")
    args = parser.parse_args()
    if not math.isfinite(args.start) or args.start < 0:
        parser.error("--start must be finite and nonnegative")
    if not math.isfinite(args.seconds) or args.seconds < 0.5:
        parser.error("--seconds must be finite and at least 0.5")
    if args.output.suffix.lower() != (".png" if args.preview else ".mp4"):
        parser.error("use .mp4 for video or .png with --preview")
    if not args.audio.is_file():
        parser.error(f"input file not found: {args.audio}")
    try:
        render(args)
    except (ImportError, OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
