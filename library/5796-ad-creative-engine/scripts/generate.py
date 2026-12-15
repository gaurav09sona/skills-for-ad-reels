#!/usr/bin/env python3
"""
generate.py — fal.ai generation runner with budget enforcement.

One manifest, one budget, one log. Every job is a fal.ai endpoint —
statics (GPT Image 2, Nano Banana, FLUX), video (Kling, Seedance), audio.

Usage:
    python3 generate.py --manifest manifest.json --budget 5.00 [--max-workers 4] [--log generations/log.jsonl]

Manifest format: see references/manifest.md. Per-job essentials:
  {
    "id": "var-1-img",
    "endpoint": "fal-ai/gpt-image-2/...",
    "kind": "image" | "video" | "audio",
    "estimated_cost": 0.06,           # REQUIRED — feeds the budget check
    "filename": "variation-1.png",
    "arguments": { ... }              # passed to fal.ai verbatim, except:
                                      #   any key ending in _url / _urls whose
                                      #   value is an existing local file path
                                      #   is auto-uploaded to fal storage first
  }

Hard behavior:
  - Refuses to submit ANYTHING if sum(estimated_cost) > --budget.
  - Refuses if any job is missing estimated_cost (no unpriced spend).
  - Downloads every output immediately (fal URLs are signed and expire).
  - Logs every job (success or failure) to the JSONL log.

Requires: pip install fal-client python-dotenv requests
"""

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

try:
    import fal_client
    import requests
except ImportError as e:
    print(f"ERROR: missing dependency ({e.name}). Run: pip install fal-client python-dotenv requests", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv()  # .env in cwd
    load_dotenv(Path.home() / ".config" / "fal" / ".env")  # global fallback
except ImportError:
    pass

if not os.getenv("FAL_KEY"):
    print("ERROR: FAL_KEY not set. Put FAL_KEY=<key> in .env (or ~/.config/fal/.env) or export it.", file=sys.stderr)
    sys.exit(1)


MEDIA_EXT = re.compile(r"\.(png|jpe?g|webp|gif|mp4|webm|mov|mp3|wav|flac|glb|obj)(\?|$)", re.I)


def upload_local_paths(arguments: dict) -> dict:
    """Auto-upload local files referenced in *_url / *_urls arguments."""
    out = {}
    for key, val in arguments.items():
        if key.endswith("_url") and isinstance(val, str) and Path(val).expanduser().is_file():
            out[key] = fal_client.upload_file(str(Path(val).expanduser()))
        elif key.endswith("_urls") and isinstance(val, list):
            out[key] = [
                fal_client.upload_file(str(Path(v).expanduser()))
                if isinstance(v, str) and Path(v).expanduser().is_file() else v
                for v in val
            ]
        else:
            out[key] = val
    return out


def extract_media_urls(obj) -> list:
    """Recursively find output media URLs in a fal.ai response."""
    urls = []
    if isinstance(obj, dict):
        for v in obj.values():
            urls.extend(extract_media_urls(v))
    elif isinstance(obj, list):
        for v in obj:
            urls.extend(extract_media_urls(v))
    elif isinstance(obj, str) and obj.startswith("http") and MEDIA_EXT.search(obj):
        urls.append(obj)
    seen, deduped = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            deduped.append(u)
    return deduped


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)


def dest_for(job: dict, url: str, index: int, output_dir: Path) -> Path:
    m = MEDIA_EXT.search(url)
    url_ext = "." + m.group(1).lower() if m else ""
    name = job.get("filename") or f"{job['id']}{url_ext}"
    p = Path(name)
    if index > 0:
        p = p.with_name(f"{p.stem}-{index + 1}{p.suffix or url_ext}")
    if not p.suffix and url_ext:
        p = p.with_suffix(url_ext)
    return output_dir / p


def loggable_arguments(arguments: dict) -> dict:
    """Keep the log readable: truncate anything huge (e.g. base64 blobs)."""
    out = {}
    for k, v in arguments.items():
        if isinstance(v, str) and len(v) > 2000:
            out[k] = v[:200] + f"...<truncated {len(v)} chars>"
        else:
            out[k] = v
    return out


def process_job(job: dict, output_dir: Path, project: str) -> dict:
    jid = job["id"]
    t0 = time.time()
    entry = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "project": project,
        "job_id": jid,
        "endpoint": job["endpoint"],
        "kind": job.get("kind", "unknown"),
        "estimated_cost": job["estimated_cost"],
        "arguments": loggable_arguments(job.get("arguments", {})),
    }
    try:
        arguments = upload_local_paths(job.get("arguments", {}))
        print(f"[{jid}] submitting to {job['endpoint']} (~${job['estimated_cost']:.2f})...")
        result = fal_client.subscribe(job["endpoint"], arguments=arguments, with_logs=False)

        urls = extract_media_urls(result)
        if not urls:
            raise RuntimeError(f"no media URLs found in response: {json.dumps(result)[:500]}")

        local_paths = []
        for i, url in enumerate(urls):
            dest = dest_for(job, url, i, output_dir)
            download(url, dest)
            local_paths.append(str(dest))

        entry.update({
            "status": "completed",
            "seed": result.get("seed"),
            "local_paths": local_paths,
            "elapsed_seconds": round(time.time() - t0, 1),
        })
        print(f"[{jid}] ✓ {len(local_paths)} file(s) → {local_paths[0]}")
    except Exception as e:
        entry.update({
            "status": "failed",
            "error": str(e)[:1000],
            "elapsed_seconds": round(time.time() - t0, 1),
        })
        print(f"[{jid}] ✗ FAILED: {e}")
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--budget", required=True, type=float,
                    help="Hard cap in USD for this run. Nothing is submitted if the manifest total exceeds it.")
    ap.add_argument("--max-workers", type=int, default=4)
    ap.add_argument("--log", default="generations/log.jsonl")
    args = ap.parse_args()

    with open(args.manifest) as f:
        manifest = json.load(f)

    jobs = manifest.get("jobs", [])
    if not jobs:
        print("ERROR: manifest has no jobs.", file=sys.stderr)
        sys.exit(1)

    unpriced = [j.get("id", "?") for j in jobs if not isinstance(j.get("estimated_cost"), (int, float))]
    if unpriced:
        print(f"ERROR: jobs missing estimated_cost: {unpriced}. Every job must be priced before it runs.", file=sys.stderr)
        sys.exit(1)

    no_endpoint = [j.get("id", "?") for j in jobs if not j.get("endpoint")]
    if no_endpoint:
        print(f"ERROR: jobs missing endpoint: {no_endpoint}.", file=sys.stderr)
        sys.exit(1)

    ids = [j["id"] for j in jobs]
    if len(ids) != len(set(ids)):
        print("ERROR: duplicate job ids in manifest.", file=sys.stderr)
        sys.exit(1)

    total = sum(j["estimated_cost"] for j in jobs)
    print(f"Project: {manifest.get('project', '(unnamed)')}")
    print(f"Jobs: {len(jobs)} | Estimated total: ${total:.2f} | Budget: ${args.budget:.2f}")

    if total > args.budget:
        print(f"\nBUDGET EXCEEDED: ${total:.2f} > ${args.budget:.2f}. Nothing was submitted.", file=sys.stderr)
        print("Trim the manifest, use cheaper models/resolutions, or raise the budget with the user's approval.", file=sys.stderr)
        sys.exit(2)

    output_dir = Path(manifest["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)
    project = manifest.get("project", "unnamed")

    entries = []
    with ThreadPoolExecutor(max_workers=min(len(jobs), args.max_workers)) as pool:
        futures = [pool.submit(process_job, j, output_dir, project) for j in jobs]
        for fut in as_completed(futures):
            entries.append(fut.result())

    order = {j["id"]: i for i, j in enumerate(jobs)}
    entries.sort(key=lambda e: order.get(e["job_id"], 999))

    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as f:
        for e in entries:
            f.write(json.dumps(e) + "\n")

    manifest["results"] = entries
    manifest["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(output_dir / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    done = [e for e in entries if e["status"] == "completed"]
    failed = [e for e in entries if e["status"] == "failed"]
    spent = sum(e["estimated_cost"] for e in done)
    print(f"\nDone: {len(done)}/{len(jobs)} succeeded, {len(failed)} failed")
    print(f"Estimated spend this run: ${spent:.2f} (logged to {log_path})")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
