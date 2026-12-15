#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为 stories.json 里的每个故事每页生成英文旁白（edge-tts，免费无需 API key）。
输出 <story_id>/voice/vo_01.mp3 ... + voice_manifest.json

在项目目录（含 stories.json）下运行：
  python scripts/make-voice.py
  python scripts/make-voice.py --story monsters
  python scripts/make-voice.py --voice en-GB-SoniaNeural --rate=-10%
"""
import argparse
import asyncio
import json
import os
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(os.environ.get("BOOKS_DIR", Path.cwd()))
FFPROBE = os.environ.get("FFPROBE") or "ffprobe"


def probe_duration(p: Path) -> float:
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 2)
    except ValueError:
        return 0.0


async def synth(text, voice, rate, pitch, out):
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    with open(out, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
    return probe_duration(out)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="en-US-AriaNeural")
    ap.add_argument("--rate", default="-10%")
    ap.add_argument("--pitch", default="+0Hz")
    ap.add_argument("--story", default="")
    args = ap.parse_args()

    data = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))
    for book in data["books"]:
        if args.story and book["id"] != args.story:
            continue
        bid = book["id"]
        vdir = ROOT / bid / "voice"
        vdir.mkdir(parents=True, exist_ok=True)
        meta = {}
        print(f"\n=== {book['title']} ===")
        for pg in book["pages"]:
            num = pg["page"]
            out = vdir / f"vo_{num}.mp3"
            dur = await synth(pg["narration"], args.voice, args.rate, args.pitch, out)
            meta[num] = {"file": str(out), "seconds": dur, "text": pg["narration"]}
            print(f"  p{num}  {dur:>6.2f}s")
        (vdir / "voice_manifest.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  合计 {sum(v['seconds'] for v in meta.values()):.1f}s -> {vdir}")


if __name__ == "__main__":
    asyncio.run(main())
