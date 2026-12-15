"""TEMPLATE - copy to scripts/make_manifest.py and fill in SOURCES for this run.

Each entry is (source id, local path, video id, uploader, title). Add every file
you actually cut from; a source that is not registered here cannot be used,
because build_background and evidence both read frame geometry from the manifest.
"""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# id -> (file, youtube id, uploader, note)
SOURCES = [
    ("src-duskveil-a", "work/sources/src-duskveil-a.mkv", "LlRyLgL8T54",
     "PlayerKai Gaming",
     "Black Myth: Wukong - The Duskveil Boss Fight + Cutscene [4K]"),
    ("src-duskveil-b", "work/sources/src-duskveil-b.mkv", "Nnex8ni2-0Q",
     "Phantom Nexus",
     "Black Myth Wukong - Duskveil Boss Fight Full + Cutscene (4K 60FPS)"),
    ("src-scorpionlord", "work/sources/src-scorpionlord.mkv", "eoIvpNrL3Mw",
     "Esoterickk",
     "Black Myth Wukong - The Scorpionlord Boss Fight (No Damage Taken)"),
    ("src-secret-area", "work/sources/src-secret-area.mkv", "mMZF0LK40A0",
     "The Bitcoin Gaming (BCG)",
     "Chapter 4 Purple Cloud Mountain Secret Area, Ultra HD 4K 60 FPS"),
    ("src-hundred-eyed", "work/sources/src-hundred-eyed.mkv", "qgbPwgMLPu8",
     "Shirrako",
     "Black Myth Wukong - Hundred-Eyed Daoist Master Boss Fight (4K 60FPS)"),
]

AUTHORIZATION = (
    "Third-party YouTube gameplay capture of Black Myth: Wukong (Game Science). "
    "Used transformatively as short commentary/lore analysis under the channel's "
    "own fair-use posture; game footage remains the publisher's IP and the "
    "capture remains the uploader's. Not cleared for licensing or resale, and "
    "cropping an uploader mark does not create usage rights."
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 22), b""):
            digest.update(block)
    return digest.hexdigest()


def probe(path: Path) -> dict:
    data = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,codec_name",
         "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout)
    stream = data["streams"][0]
    return {
        "width": stream["width"],
        "height": stream["height"],
        "frameRate": stream["r_frame_rate"],
        "codec": stream["codec_name"],
        "durationSeconds": round(float(data["format"]["duration"]), 3),
    }


def main() -> None:
    sources = []
    for source_id, rel, video_id, uploader, title in SOURCES:
        path = ROOT / rel
        if not path.exists():
            print(f"MISSING {source_id} -> {rel}")
            continue
        info = probe(path)
        print(f"{source_id:18s} {info['width']}x{info['height']} "
              f"{info['frameRate']} {info['durationSeconds']:8.2f}s  hashing...",
              flush=True)
        sources.append({
            "id": source_id,
            "path": rel,
            "sourceUrl": f"https://www.youtube.com/watch?v={video_id}",
            "uploader": uploader,
            "title": title,
            "authorization": AUTHORIZATION,
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
            **info,
        })

    out = ROOT / "work" / "source_manifest.json"
    out.write_text(json.dumps({"sources": sources}, indent=2), encoding="utf-8")
    print(f"\nwrote {out}  sources={len(sources)}")


if __name__ == "__main__":
    main()
