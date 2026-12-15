#!/usr/bin/env python3
"""Runway API adapter for image/video generation. Credentials are read from the process environment."""
from __future__ import annotations
import argparse, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

BASE = "https://api.dev.runwayml.com/v1"
API_VERSION = "2024-11-06"

def request(method: str, url: str, payload=None, timeout=90):
    token = os.getenv("RUNWAYML_API_SECRET") or os.getenv("RUNWAY_API_KEY")
    if not token:
        raise RuntimeError("Runway API key missing. Connect an authorized Runway provider or set RUNWAYML_API_SECRET in the secure runtime; never put it in the Skill ZIP.")
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Authorization": f"Bearer {token}", "X-Runway-Version": API_VERSION, "Accept": "application/json"}
    if data is not None: headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            blob = response.read()
            return json.loads(blob.decode()) if blob else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"Runway API HTTP {exc.code}: {detail[:1800]}") from exc

def poll_task(task_id: str, wait_seconds: int, timeout_seconds: int) -> dict:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        task = request("GET", f"{BASE}/tasks/{task_id}")
        status = str(task.get("status", "")).upper()
        print(json.dumps({"taskId": task_id, "status": status}, ensure_ascii=False), flush=True)
        if status == "SUCCEEDED": return task
        if status in {"FAILED", "CANCELLED", "THROTTLED"}:
            raise RuntimeError(f"Runway task {task_id} ended with {status}: {task.get('failure') or task.get('error') or task}")
        time.sleep(max(5, wait_seconds))
    raise TimeoutError(f"Runway task {task_id} did not finish within {timeout_seconds}s")

def download(url: str, output: Path):
    output.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "NEXORA-Animation-Engine/1.9.0"})
    with urllib.request.urlopen(req, timeout=180) as r, output.open("wb") as f:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk: break
            f.write(chunk)
    if not output.exists() or output.stat().st_size < 1024:
        raise RuntimeError("Downloaded provider asset is empty or too small.")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("image", "text-to-video", "image-to-video"):
        p = sub.add_parser(name)
        p.add_argument("--prompt", required=True)
        p.add_argument("--model", default=None)
        p.add_argument("--ratio", default="16:9")
        p.add_argument("--output", required=True)
        p.add_argument("--timeout", type=int, default=900)
        p.add_argument("--duration", type=int, default=5)
        if name == "image-to-video": p.add_argument("--image-url", required=True, help="Publicly reachable HTTPS image URL")
    args = ap.parse_args()
    defaults = {"image": "gen4_image_turbo", "text-to-video": "gen4.5", "image-to-video": "gen4.5"}
    model = args.model or defaults[args.command]
    ratio_aliases = {"16:9":"1280:720", "9:16":"720:1280", "1:1":"960:960"}
    ratio = ratio_aliases.get(args.ratio, args.ratio)
    if args.command == "image":
        endpoint = f"{BASE}/text_to_image"
        payload = {"model": model, "promptText": args.prompt, "ratio": ratio}
    elif args.command == "text-to-video":
        endpoint = f"{BASE}/text_to_video"
        if not 2 <= args.duration <= 10:
            raise SystemExit("Runway default video task duration must be 2–10 seconds; use multiple shots for longer sequences.")
        payload = {"model": model, "promptText": args.prompt, "ratio": ratio, "duration": args.duration, "audio": False}
    else:
        endpoint = f"{BASE}/image_to_video"
        if not 2 <= args.duration <= 10:
            raise SystemExit("Runway default image-to-video duration must be 2–10 seconds.")
        payload = {"model": model, "promptImage": args.image_url, "promptText": args.prompt, "position": "first", "ratio": ratio, "duration": args.duration, "audio": False}
    task = request("POST", endpoint, payload)
    task_id = str(task.get("id", ""))
    if not task_id: raise RuntimeError(f"Runway create-task response has no task id: {task}")
    print(f"[NEXORA] Runway task created: {task_id}", flush=True)
    completed = poll_task(task_id, 5, args.timeout)
    outputs = completed.get("output") or []
    if not outputs: raise RuntimeError(f"Runway task succeeded without an output URL: {completed}")
    out = Path(args.output).expanduser().resolve()
    download(str(outputs[0]), out)
    report = {"status": "downloaded", "provider": "Runway", "taskId": task_id, "model": model,
              "kind": args.command, "prompt": args.prompt, "ratio": ratio,
              "output": str(out), "bytes": out.stat().st_size,
              "note": "Provider output URLs are temporary; the asset has been downloaded to local storage."}
    out.with_suffix(out.suffix + ".provider.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    try: main()
    except Exception as exc:
        print(f"[NEXORA Runway] {exc}", file=sys.stderr); raise SystemExit(1)
