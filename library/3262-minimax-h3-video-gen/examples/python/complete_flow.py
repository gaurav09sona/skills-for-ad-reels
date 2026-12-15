#!/usr/bin/env python3
"""MiniMax H3 text-to-video: create, poll, and print the final URL."""

import json
import os
import sys
import time
import urllib.error
import urllib.request

API_BASE = os.getenv("EVOLINK_API_BASE", "https://api.evolink.ai")
API_KEY = os.getenv("EVOLINK_API_KEY")
TIMEOUT_SECONDS = 900

if not API_KEY:
    raise SystemExit("EVOLINK_API_KEY is not set")


def request_json(method: str, path: str, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Authorization": f"Bearer {API_KEY}"}
    if payload is not None:
        headers.update(
            {
                "Content-Type": "application/json",
                "X-EvoLink-Source": "skill",
                "X-EvoLink-Skill": "minimax-h3-video-gen",
                "X-EvoLink-Package": "evolink-minimax-h3-skill",
                "X-EvoLink-Campaign": "minimax-h3-video-gen",
                "X-EvoLink-Touchpoint": "first_run",
            }
        )
    req = urllib.request.Request(f"{API_BASE}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


MODEL = "minimax-h3-text-to-video"
models = request_json("GET", "/v1/models").get("data") or []
if not any(item.get("id") == MODEL for item in models):
    raise SystemExit(
        f"Model {MODEL!r} is not listed by GET /v1/models for this key; "
        "no generation task was submitted"
    )
print(f"MODEL_AVAILABLE=true model={MODEL}", flush=True)

created = request_json(
    "POST",
    "/v1/videos/generations",
    {
        "model": MODEL,
        "prompt": "A cinematic macro shot of a green glass frog breathing on a rain-covered leaf",
        "duration": 5,
        "quality": "2k",
        "aspect_ratio": "16:9",
    },
)
task_id = created.get("id")
if not task_id:
    raise SystemExit(f"Create response did not contain id: {created}")

print(f"TASK_SUBMITTED: task_id={task_id}", flush=True)
deadline = time.monotonic() + TIMEOUT_SECONDS
while time.monotonic() < deadline:
    task = request_json("GET", f"/v1/tasks/{task_id}")
    status = task.get("status")
    if status == "completed":
        results = task.get("results") or []
        if not results:
            raise SystemExit(f"Task completed without results: {task}")
        for result in results:
            print(f"RESULT_URL={result}")
        sys.exit(0)
    if status == "failed":
        raise SystemExit(f"Task failed: {task.get('error')}")
    if status not in {"pending", "processing"}:
        raise SystemExit(f"Unexpected task status: {status}")
    print(f"STATUS_UPDATE: status={status} progress={task.get('progress', 0)}", flush=True)
    time.sleep(10)

raise SystemExit(f"POLL_TIMEOUT: task_id={task_id}")
