"""Reusable Wikimedia REST API portrait downloader for news documentary A-roll.
Usage:
    python fetch_wikimedia_portraits.py <output_dir> <filename1=WikiTitle1> [filename2=WikiTitle2 ...]
Example:
    python fetch_wikimedia_portraits.py ./assets jensen_huang.jpg=Jensen_Huang elon_musk.jpg=Elon_Musk
"""
import json
import os
import sys
import urllib.parse
import urllib.request

HEADERS = {"User-Agent": "NewsDocumentaryBuilder/1.0 (https://example.org)"}


def fetch_wiki_image(page_title: str, out_path: str):
    api_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(page_title)}"
    req = urllib.request.Request(api_url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    candidates = []
    if "thumbnail" in data and data["thumbnail"].get("source"):
        candidates.append(data["thumbnail"]["source"])
    if "originalimage" in data and data["originalimage"].get("source"):
        candidates.append(data["originalimage"]["source"])
    if not candidates:
        raise RuntimeError(f"No portrait found on Wikipedia for {page_title}")

    for url in candidates:
        try:
            ireq = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(ireq, timeout=20) as iresp:
                raw = iresp.read()
            with open(out_path, "wb") as f:
                f.write(raw)
            print(f"OK {os.path.basename(out_path)} ({len(raw)//1024} KB) <- {page_title}", flush=True)
            return
        except Exception as exc:
            print(f"  Retry fallback for {page_title}: {exc}", flush=True)
    raise RuntimeError(f"Failed downloading portrait for {page_title}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python fetch_wikimedia_portraits.py <output_dir> <file.jpg=Wiki_Title> ...")
        sys.exit(1)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    for pair in sys.argv[2:]:
        fname, title = pair.split("=", 1)
        try:
            fetch_wiki_image(title, os.path.join(out_dir, fname))
        except Exception as exc:
            print(f"ERROR {fname}: {exc}", flush=True)


if __name__ == "__main__":
    main()
