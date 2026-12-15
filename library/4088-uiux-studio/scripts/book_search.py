#!/usr/bin/env python3
"""Search the UI/UX reference books (PDFs) behind the uiux-studio skill.

The books live outside the skill (default G:\\Books\\UIUX, override with
--books-dir or the UIUX_BOOKS_DIR environment variable). Text is extracted once
with pdftotext (or pypdf if pdftotext is missing) and cached per page under
~/.cache/uiux-studio/books, so later searches are instant.

Any PDF dropped into the folder becomes searchable. The five core books get
short aliases: head, spiekermann, brown, spencer, chimero.

Usage:
  python book_search.py list
  python book_search.py search "content inventory" [--book spencer] [--max 8]
  python book_search.py search easing exit --any
  python book_search.py page spencer 190 [191]

Page numbers are PDF pages (1-based), not the printed folio. Cite them as
"Spencer, PDF p. 190".
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

DEFAULT_BOOKS_DIR = r"G:\Books\UIUX"
CACHE_DIR = os.path.join(os.path.expanduser("~"), ".cache", "uiux-studio", "books")

KNOWN_BOOKS = {
    "animation-in-design-systems": ("head", "Val Head, Animation in Design Systems (Adobe, 2019)"),
    "stop_stealing_sheep": ("spiekermann", "Erik Spiekermann, Stop Stealing Sheep & Find Out How Type Works (4th ed.)"),
    "combiningtypefaces": ("brown", "Tim Brown, Combining Typefaces (Five Simple Steps, 2013)"),
    "practicalguidetoinformationarchitecture": ("spencer", "Donna Spencer, A Practical Guide to Information Architecture"),
    "tsod-1.01": ("chimero", "Frank Chimero, The Shape of Design (2012)"),
}
EXTRA_ALIASES = {"sheep": "spiekermann", "ia": "spencer", "motion": "head", "shape": "chimero"}


def books_dir(arg):
    return arg or os.environ.get("UIUX_BOOKS_DIR") or DEFAULT_BOOKS_DIR


def discover(directory):
    if not os.path.isdir(directory):
        sys.exit(
            f"Books folder not found: {directory}\n"
            "Pass --books-dir <folder> or set UIUX_BOOKS_DIR to the folder holding the PDFs."
        )
    books = []
    for name in sorted(os.listdir(directory)):
        if not name.lower().endswith(".pdf"):
            continue
        stem = os.path.splitext(name)[0]
        alias, title = KNOWN_BOOKS.get(stem.lower(), (re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-"), stem))
        books.append({"alias": alias, "title": title, "path": os.path.join(directory, name)})
    return books


def extract_pages(path):
    """Return a list of page texts, using a per-file cache keyed by size and mtime."""
    st = os.stat(path)
    stem = os.path.splitext(os.path.basename(path))[0]
    cache = os.path.join(CACHE_DIR, f"{stem}-{st.st_size}-{int(st.st_mtime)}.json")
    if os.path.exists(cache):
        with open(cache, encoding="utf-8") as fh:
            return json.load(fh)

    pages = None
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True)
        if out.returncode == 0:
            text = out.stdout.decode("utf-8", errors="replace")
            pages = text.split("\f")
            if pages and not pages[-1].strip():
                pages.pop()
    if pages is None:
        try:
            from pypdf import PdfReader  # optional fallback
        except ImportError:
            sys.exit("Need pdftotext (poppler/xpdf, ships with Git for Windows) or `pip install pypdf`.")
        pages = [p.extract_text() or "" for p in PdfReader(path).pages]

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(cache, "w", encoding="utf-8") as fh:
        json.dump(pages, fh)
    return pages


def pick(books, wanted):
    if not wanted:
        return books
    names = {EXTRA_ALIASES.get(w.strip().lower(), w.strip().lower()) for w in wanted.split(",")}
    chosen = [b for b in books if b["alias"] in names]
    if not chosen:
        sys.exit(f"No book matches {wanted!r}. Run `list` to see aliases.")
    return chosen


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def snippets(page_text, terms, width, limit=2):
    flat = squash(page_text)
    low = flat.lower()
    found, last_end = [], -1
    for term in terms:
        for m in re.finditer(re.escape(term), low):
            start = max(0, m.start() - width // 2)
            if start < last_end:
                continue
            end = min(len(flat), m.end() + width // 2)
            found.append(("..." if start else "") + flat[start:end] + ("..." if end < len(flat) else ""))
            last_end = end
            if len(found) >= limit:
                return found
    return found


def cmd_list(books):
    for b in books:
        pages = extract_pages(b["path"])
        print(f"{b['alias']:<14} {len(pages):>4} pages  {b['title']}")


def cmd_search(books, query, max_hits, width, any_term):
    phrase = query.strip().lower()
    terms = [t for t in re.split(r"\s+", phrase) if t]
    hits = []
    for b in books:
        for i, text in enumerate(extract_pages(b["path"]), start=1):
            low = squash(text).lower()
            counts = [low.count(t) for t in terms]
            if any_term:
                if not any(counts):
                    continue
            elif not all(counts):
                continue
            score = sum(counts) + (10 * low.count(phrase) if len(terms) > 1 else 0)
            hits.append((score, b, i, text))
    hits.sort(key=lambda h: -h[0])
    if not hits:
        print(f"No pages match {query!r}. Try fewer words, --any, or a synonym.")
        return
    order = [phrase] + terms if len(terms) > 1 else terms
    for score, b, i, text in hits[:max_hits]:
        print(f"[{b['alias']} p.{i}] (score {score})")
        for s in snippets(text, order, width):
            print(f"    {s}")
    if len(hits) > max_hits:
        print(f"... {len(hits) - max_hits} more pages. Narrow with --book or more words.")


def cmd_page(books, alias, first, last):
    book = pick(books, alias)[0]
    pages = extract_pages(book["path"])
    last = min(last or first, first + 4, len(pages))
    for n in range(first, last + 1):
        if 1 <= n <= len(pages):
            print(f"===== {book['alias']} p.{n} / {len(pages)} =====")
            print(pages[n - 1].strip())


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--books-dir", help=f"folder of PDFs (default: $UIUX_BOOKS_DIR or {DEFAULT_BOOKS_DIR})")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list books, aliases and page counts")
    s = sub.add_parser("search", help="find pages containing all the words (or --any)")
    s.add_argument("query")
    s.add_argument("--book", help="comma-separated aliases, e.g. head,spencer")
    s.add_argument("--max", type=int, default=10)
    s.add_argument("--width", type=int, default=320, help="snippet width in characters")
    s.add_argument("--any", action="store_true", help="match pages containing any word")
    p = sub.add_parser("page", help="print one page, or a range of up to 5")
    p.add_argument("book")
    p.add_argument("first", type=int)
    p.add_argument("last", type=int, nargs="?")
    args = ap.parse_args()

    books = discover(books_dir(args.books_dir))
    if args.cmd == "list":
        cmd_list(books)
    elif args.cmd == "search":
        cmd_search(pick(books, args.book), args.query, args.max, args.width, args.any)
    else:
        cmd_page(books, args.book, args.first, args.last)


if __name__ == "__main__":
    main()
