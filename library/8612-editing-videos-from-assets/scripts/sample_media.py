"""Build traceable representative shots, contact sheets, and optional proxies."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Optional

from media_utils import atomic_write_json, find_executable, normalize_path, read_json, run_command
from shot_analysis import analyze_manifest


def _make_proxy(source: Path, destination: Path, ffmpeg: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    run_command(
        [
            ffmpeg,
            "-y",
            "-v",
            "error",
            "-i",
            str(source),
            "-vf",
            "scale=640:-2",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "30",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(destination),
        ]
    )


def _make_proxies(
    manifest: dict[str, Any], work_dir: Path, ffmpeg: str
) -> list[dict[str, str]]:
    proxies = []
    for asset in manifest["assets"]:
        if asset["kind"] != "video":
            continue
        destination = work_dir / "proxies" / f"{asset['id']}.mp4"
        _make_proxy(Path(asset["path"]), destination, ffmpeg)
        proxies.append({"asset_id": asset["id"], "path": normalize_path(destination)})
    return proxies


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Manifest JSON path")
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--make-proxies", action="store_true")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    manifest_path = args.manifest.expanduser().resolve()
    if not manifest_path.is_file():
        print(f"Manifest does not exist: {manifest_path}", file=sys.stderr)
        return 2
    ffmpeg = find_executable(args.ffmpeg)
    manifest = read_json(manifest_path)
    work_dir = args.work_dir.expanduser().resolve()
    result = analyze_manifest(
        manifest,
        work_dir,
        ffmpeg=ffmpeg,
        manifest_path=manifest_path,
    )
    result["proxies"] = (
        _make_proxies(manifest, work_dir, ffmpeg) if args.make_proxies else []
    )
    output = work_dir / "shots.json"
    atomic_write_json(output, result)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
