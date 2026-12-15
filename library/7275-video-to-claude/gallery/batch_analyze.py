#!/usr/bin/env python3
"""Batch analyze GIFs from Are.na channel for gallery."""

import subprocess
import json
import os
import sys

# GIFs from Are.na interactions channel
GIFS = [
    {
        "id": "screenshots",
        "title": "Screenshots Toggle",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/23840188/original_6f9638104ad46818e6e2f9b812796537.gif",
        "creator": "Pavel Shumakov"
    },
    {
        "id": "emoji-chips",
        "title": "Emoji Choice Chips",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/38732256/original_7e867a2a59cc64b27ca7d9f2926a6cd6.gif",
        "creator": "Denis Kopylov"
    },
    {
        "id": "reveal-copy",
        "title": "Reveal & Copy",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/35165383/original_36e25a89b9ca0d63c88e71ebcbaea24e.gif",
        "creator": "Nicky Knicky"
    },
    {
        "id": "toggle-switch",
        "title": "Toggle Switch",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/42459684/original_d335894ddfa4989f3e09be88f249326d.gif",
        "creator": "Nicky Knicky"
    },
    {
        "id": "screen-recording",
        "title": "Screen Recording",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/41527102/original_5fd69fbfd03a0dc1ed662a4a4d52b81e.gif",
        "creator": "Nicky Knicky"
    },
    {
        "id": "floating-menu",
        "title": "Floating Menu",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/40186180/original_f6a57d088e6095f52b6510951e982d61.gif",
        "creator": "Nicky Knicky"
    },
    {
        "id": "threads-scratch",
        "title": "Threads Scratch Icons",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/29487932/original_75fb8f350f1c3a64a6148ddba68946bd.gif",
        "creator": "sasha barabonova"
    },
    {
        "id": "button-morph",
        "title": "Button Morph",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/27607785/original_f5967ea911e040d6a7feb7823ceb20e5.gif",
        "creator": "Nicky Knicky"
    },
    {
        "id": "card-expand",
        "title": "Card Expand",
        "url": "https://d2w9rnfcy7mm78.cloudfront.net/27474713/original_c3c36b5aaa18e9944751c84d01e57bb4.gif",
        "creator": "Nicky Knicky"
    }
]

SCRIPT_PATH = "/Users/satoshi/video-to-claude/scripts/video_to_claude.py"
SPECS_DIR = "/Users/satoshi/video-to-claude/gallery/specs"

def analyze_gif(gif_info):
    """Run video_to_claude.py --pro --micro on a GIF."""
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Analyzing: {gif_info['title']} ({gif_info['id']})", file=sys.stderr)
    print(f"URL: {gif_info['url']}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

    try:
        result = subprocess.run(
            ["python3", SCRIPT_PATH, "--pro", "--micro", gif_info["url"]],
            capture_output=True,
            text=True,
            timeout=300  # 5 min timeout
        )

        if result.returncode != 0:
            print(f"ERROR: {result.stderr}", file=sys.stderr)
            return None

        # Parse JSON output
        spec = json.loads(result.stdout)

        # Add metadata
        spec["_meta"] = {
            "id": gif_info["id"],
            "title": gif_info["title"],
            "original_url": gif_info["url"],
            "creator": gif_info["creator"]
        }

        return spec

    except subprocess.TimeoutExpired:
        print(f"TIMEOUT: Analysis took too long", file=sys.stderr)
        return None
    except json.JSONDecodeError as e:
        print(f"JSON ERROR: {e}", file=sys.stderr)
        print(f"Raw output: {result.stdout[:500]}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return None


def main():
    os.makedirs(SPECS_DIR, exist_ok=True)

    results = []
    for gif in GIFS:
        spec_file = os.path.join(SPECS_DIR, f"{gif['id']}.json")

        # Skip if already processed
        if os.path.exists(spec_file):
            print(f"Skipping {gif['id']} (already exists)", file=sys.stderr)
            with open(spec_file) as f:
                results.append(json.load(f))
            continue

        spec = analyze_gif(gif)
        if spec:
            with open(spec_file, 'w') as f:
                json.dump(spec, f, indent=2)
            results.append(spec)
            print(f"Saved: {spec_file}", file=sys.stderr)
        else:
            print(f"FAILED: {gif['id']}", file=sys.stderr)

    # Write combined manifest
    manifest_file = os.path.join(SPECS_DIR, "_manifest.json")
    with open(manifest_file, 'w') as f:
        json.dump({
            "total": len(GIFS),
            "processed": len(results),
            "specs": results
        }, f, indent=2)

    print(f"\n{'='*60}", file=sys.stderr)
    print(f"COMPLETE: {len(results)}/{len(GIFS)} processed", file=sys.stderr)
    print(f"Manifest: {manifest_file}", file=sys.stderr)


if __name__ == "__main__":
    main()
