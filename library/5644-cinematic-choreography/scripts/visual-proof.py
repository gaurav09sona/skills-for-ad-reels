"""Build a neutral, lossless-in-time, silent comparison for two blind video reviewers."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess
import sys


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
        return h.hexdigest()


def inspect(path):
    stream = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
        "-show_entries", "stream=width,height,avg_frame_rate,nb_read_frames,duration",
        "-of", "json", path]))["streams"][0]
    rate = Fraction(stream["avg_frame_rate"])
    frames = int(stream["nb_read_frames"])
    if not 0 < frames / rate <= 120 or abs(float(stream["duration"]) * rate - frames) > .5:
        raise ValueError("Expected a constant-rate clip of at most 120 seconds")
    return Fraction(stream["width"], stream["height"]), rate, frames


if __name__ == "__main__":
    original, candidate, root = map(Path, sys.argv[1:])
    aspect, rate, frames = inspect(original)
    if inspect(candidate) != (aspect, rate, frames):
        raise ValueError("Match aspect, rate and frame count before comparison")
    before, after = digest(original), digest(candidate)
    if before == after:
        raise ValueError("Unchanged candidate")
    root.mkdir(parents=True, exist_ok=False)
    output = root / "comparison.mp4"
    width = 2 * round(min(480, 854 * aspect) / 2)
    height = 2 * round(width / aspect / 2)
    filters = "".join(f"[{i}:v]setpts=PTS-STARTPTS,scale={width}:{height}:flags=lanczos,setsar=1[v{i}];" for i in (0, 1))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", original, "-i", candidate,
                    "-filter_complex", filters + "[v0][v1]hstack=inputs=2:shortest=1[v]", "-map", "[v]",
                    "-map_metadata", "-1", "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", output], check=True)
    if inspect(output)[1:] != (rate, frames) or digest(original) != before or digest(candidate) != after:
        raise ValueError("Inputs changed or comparison timing drifted")
    proof = dict(originalSha256=before, candidateSha256=after, sourceSha256=digest(output),
                 durationSeconds=float(frames / rate))
    (root / "proof.json").write_text(json.dumps(proof, indent=2) + "\n")
