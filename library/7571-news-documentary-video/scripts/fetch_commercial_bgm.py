"""Download CC BY 4.0 commercial-use news/investigative music from Incompetech (Kevin MacLeod).
Usage:
    python fetch_commercial_bgm.py <output_music_dir>
"""
import os
import sys
import urllib.request

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

TRACKS = {
    "NewsSting.mp3": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/NewsSting.mp3",
    "The_Complex.mp3": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/The%20Complex.mp3",
    "News_Theme.mp3": "https://incompetech.com/music/royalty-free/mp3-royaltyfree/News%20Theme.mp3",
}


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "./music"
    os.makedirs(out_dir, exist_ok=True)
    for fname, url in TRACKS.items():
        out = os.path.join(out_dir, fname)
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as r:
                data = r.read()
            with open(out, "wb") as f:
                f.write(data)
            print(f"OK {fname} ({len(data)//1024} KB)", flush=True)
        except Exception as exc:
            print(f"ERROR {fname}: {exc}", flush=True)


if __name__ == "__main__":
    main()
