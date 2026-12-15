#!/usr/bin/env python3
"""
gallery.py — build a local, self-contained HTML gallery from generations/log.jsonl.

Usage:
    python3 gallery.py --log generations/log.jsonl --out generations/gallery.html

Reads every completed entry in the log, renders a dark masonry grid of images
and videos. Click any card for the full prompt, model, cost, seed, and file
path (with a copy button). Filter by project or model. No server, no deps —
just open the file.
"""

import argparse
import html
import json
import os
import sys
from pathlib import Path

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Generations</title>
<style>
  :root {{
    --bg: #0d0d0f; --card: #17171b; --border: #26262c;
    --text: #e8e8ea; --dim: #8a8a93; --accent: #7c9cff;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: var(--bg); color: var(--text); font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; padding: 24px; }}
  header {{ display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap; margin-bottom: 20px; }}
  h1 {{ font-size: 20px; font-weight: 700; }}
  .stats {{ color: var(--dim); font-size: 13px; }}
  .filters {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 20px; }}
  select {{ background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 6px 10px; font-size: 13px; }}
  .grid {{ columns: 4 260px; column-gap: 14px; }}
  .card {{ break-inside: avoid; margin-bottom: 14px; background: var(--card); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; cursor: pointer; transition: border-color .15s; }}
  .card:hover {{ border-color: var(--accent); }}
  .card img, .card video {{ width: 100%; display: block; }}
  .meta {{ padding: 8px 10px; display: flex; justify-content: space-between; gap: 8px; font-size: 12px; color: var(--dim); }}
  .meta .model {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .meta .cost {{ color: var(--accent); flex-shrink: 0; }}
  dialog {{ background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 14px; padding: 0; max-width: 860px; width: 92vw; max-height: 90vh; }}
  dialog::backdrop {{ background: rgba(0,0,0,.75); }}
  .modal-media {{ max-height: 55vh; display: flex; justify-content: center; background: #000; }}
  .modal-media img, .modal-media video {{ max-width: 100%; max-height: 55vh; object-fit: contain; }}
  .modal-body {{ padding: 16px 20px 20px; overflow-y: auto; }}
  .modal-body h3 {{ font-size: 13px; text-transform: uppercase; letter-spacing: .05em; color: var(--dim); margin: 14px 0 4px; }}
  .modal-body h3:first-child {{ margin-top: 0; }}
  .prompt {{ white-space: pre-wrap; background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; font-size: 13px; }}
  .kv {{ display: grid; grid-template-columns: 110px 1fr; gap: 4px 12px; font-size: 13px; }}
  .kv .k {{ color: var(--dim); }}
  .path {{ font-family: ui-monospace, monospace; font-size: 12px; word-break: break-all; }}
  button.copy {{ background: none; border: 1px solid var(--border); color: var(--accent); border-radius: 6px; padding: 2px 8px; font-size: 12px; cursor: pointer; margin-left: 8px; }}
  .close {{ position: sticky; top: 0; float: right; margin: 10px; background: rgba(0,0,0,.5); border: none; color: #fff; border-radius: 50%; width: 30px; height: 30px; font-size: 16px; cursor: pointer; }}
</style>
</head>
<body>
<header>
  <h1>Generations</h1>
  <span class="stats">{count} assets · est. ${total:.2f} total</span>
</header>
<div class="filters">
  <select id="f-project"><option value="">All projects</option>{project_opts}</select>
  <select id="f-model"><option value="">All models</option>{model_opts}</select>
</div>
<div class="grid" id="grid">{cards}</div>
<dialog id="modal">
  <button class="close" onclick="modal.close()">✕</button>
  <div class="modal-media" id="m-media"></div>
  <div class="modal-body">
    <h3>Prompt</h3><div class="prompt" id="m-prompt"></div>
    <h3>Details</h3>
    <div class="kv">
      <span class="k">Model</span><span id="m-model"></span>
      <span class="k">Project</span><span id="m-project"></span>
      <span class="k">Est. cost</span><span id="m-cost"></span>
      <span class="k">Seed</span><span id="m-seed"></span>
      <span class="k">Generated</span><span id="m-time"></span>
      <span class="k">File</span><span class="path"><span id="m-path"></span><button class="copy" onclick="copyPath()">copy</button></span>
    </div>
  </div>
</dialog>
<script>
const DATA = {data_json};
const modal = document.getElementById('modal');
let current = null;
function openModal(i) {{
  current = DATA[i];
  const m = document.getElementById('m-media');
  m.innerHTML = current.is_video
    ? `<video src="${{current.src}}" controls autoplay loop muted></video>`
    : `<img src="${{current.src}}">`;
  document.getElementById('m-prompt').textContent = current.prompt || '(no prompt logged)';
  document.getElementById('m-model').textContent = current.endpoint;
  document.getElementById('m-project').textContent = current.project;
  document.getElementById('m-cost').textContent = '$' + current.cost.toFixed(2);
  document.getElementById('m-seed').textContent = current.seed ?? '—';
  document.getElementById('m-time').textContent = current.timestamp;
  document.getElementById('m-path').textContent = current.abs_path;
  modal.showModal();
}}
function copyPath() {{ navigator.clipboard.writeText(current.abs_path); }}
function applyFilters() {{
  const p = document.getElementById('f-project').value;
  const mo = document.getElementById('f-model').value;
  document.querySelectorAll('.card').forEach(c => {{
    const d = DATA[+c.dataset.i];
    c.style.display = (!p || d.project === p) && (!mo || d.endpoint === mo) ? '' : 'none';
  }});
}}
document.getElementById('f-project').onchange = applyFilters;
document.getElementById('f-model').onchange = applyFilters;
modal.addEventListener('click', e => {{ if (e.target === modal) modal.close(); }});
modal.addEventListener('close', () => document.getElementById('m-media').innerHTML = '');
</script>
</body>
</html>
"""

VIDEO_EXT = {".mp4", ".webm", ".mov"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default="generations/log.jsonl")
    ap.add_argument("--out", default="generations/gallery.html")
    args = ap.parse_args()

    log_path = Path(args.log)
    if not log_path.exists():
        print(f"ERROR: log not found: {log_path}", file=sys.stderr)
        sys.exit(1)

    out_path = Path(args.out)
    out_dir = out_path.parent.resolve()

    items = []
    with open(log_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("status") != "completed":
                continue
            for p in e.get("local_paths", []):
                ap_ = Path(p).resolve()
                if not ap_.exists():
                    continue
                items.append({
                    "src": os.path.relpath(ap_, out_dir),
                    "abs_path": str(ap_),
                    "is_video": ap_.suffix.lower() in VIDEO_EXT,
                    "prompt": (e.get("arguments") or {}).get("prompt", ""),
                    "endpoint": e.get("endpoint", "?"),
                    "project": e.get("project", "?"),
                    "cost": float(e.get("estimated_cost") or 0),
                    "seed": e.get("seed"),
                    "timestamp": e.get("timestamp", ""),
                })

    items.reverse()  # newest first

    cards = []
    for i, it in enumerate(items):
        media = (
            f'<video src="{html.escape(it["src"])}" muted loop onmouseover="this.play()" onmouseout="this.pause()"></video>'
            if it["is_video"] else f'<img src="{html.escape(it["src"])}" loading="lazy">'
        )
        model_short = it["endpoint"].split("/")[-2] if it["endpoint"].count("/") > 1 else it["endpoint"]
        cards.append(
            f'<div class="card" data-i="{i}" onclick="openModal({i})">{media}'
            f'<div class="meta"><span class="model">{html.escape(model_short)}</span>'
            f'<span class="cost">${it["cost"]:.2f}</span></div></div>'
        )

    projects = sorted({it["project"] for it in items})
    models = sorted({it["endpoint"] for it in items})
    page = PAGE.format(
        count=len(items),
        total=sum(it["cost"] for it in items),
        project_opts="".join(f'<option>{html.escape(p)}</option>' for p in projects),
        model_opts="".join(f'<option>{html.escape(m)}</option>' for m in models),
        cards="".join(cards),
        data_json=json.dumps(items),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page)
    print(f"Gallery: {out_path.resolve()} ({len(items)} assets)")


if __name__ == "__main__":
    main()
