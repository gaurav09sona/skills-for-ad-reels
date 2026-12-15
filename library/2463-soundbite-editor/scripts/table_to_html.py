#!/usr/bin/env python3
"""
table_to_html.py -- Convert pipe-delimited sentence table from summarize_transcript.py
into a self-contained, filterable HTML file.

Usage (from file):
    python table_to_html.py transcript_table.txt > table.html

Usage (piped):
    python summarize_transcript.py transcript.json --fps 25 | python table_to_html.py > table.html
"""

import sys
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Convert pipe-delimited transcript table to HTML.")
    parser.add_argument("input", nargs="?", type=Path, help="Path to pipe-delimited table file (default: stdin)")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            rows = [l.rstrip() for l in f if l.strip()]
    else:
        rows = [l.rstrip() for l in sys.stdin if l.strip()]

    if not rows:
        print("No input received.", file=sys.stderr)
        sys.exit(1)

    header = rows[0].split("|")
    data = [r.split("|") for r in rows[1:]]

    header_html = "".join(f"<th>{h}</th>" for h in header)
    rows_html = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
        for r in data if len(r) == len(header)
    )

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Transcript Table</title>
  <style>
    body {{ font-family: sans-serif; padding: 1rem; }}
    input {{ margin-bottom: 1rem; padding: .4rem; width: 100%; box-sizing: border-box; border: 1px solid #ccc; border-radius: 4px; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th {{ background: #333; color: #fff; padding: .4rem; text-align: left; }}
    td {{ padding: .3rem .4rem; border-bottom: 1px solid #ddd; vertical-align: top; }}
    tr:nth-child(even) {{ background: #f5f5f5; }}
  </style>
</head>
<body>
  <input id="f" placeholder="Filter by speaker, keyword, or timecode..." oninput="filter()">
  <table id="t">
    <thead><tr>{header_html}</tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
  <script>
    function filter() {{
      var v = document.getElementById("f").value.toLowerCase();
      document.querySelectorAll("#t tbody tr").forEach(r => {{
        r.style.display = r.innerText.toLowerCase().includes(v) ? "" : "none";
      }});
    }}
  </script>
</body>
</html>"""

    print(html)


if __name__ == "__main__":
    main()
