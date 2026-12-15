#!/usr/bin/env python3
"""
Seedance 2.0 API client via Volcano Ark.
Models: doubao-seedance-2-0-260128 / doubao-seedance-2-0-fast-260128
Docs:   https://www.volcengine.com/docs/82379/2291680
"""

import os, sys, json, time, urllib.request, urllib.error

API_BASE = "https://ark.cn-beijing.volces.com/api/v3"
MODEL_STANDARD = "doubao-seedance-2-0-260128"
MODEL_FAST = "doubao-seedance-2-0-fast-260128"

RATIO_PRESETS = {
    "21:9": "21:9", "ultrawide": "21:9",
    "16:9": "16:9", "landscape": "16:9",
    "4:3": "4:3",
    "1:1": "1:1", "square": "1:1",
    "3:4": "3:4",
    "9:16": "9:16", "portrait": "9:16",
    "adaptive": "adaptive",
}

VALID_RATIOS = {"21:9", "16:9", "4:3", "1:1", "3:4", "9:16", "adaptive"}
VALID_RESOLUTIONS = {"480p", "720p", "1080p"}


# ---- Low-level API ----

def call_api(key, method, path, body=None, retries=2):
    url = f"{API_BASE}{path}"
    data = json.dumps(body).encode() if body else None
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {key}",
    }
    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode()
            if e.code >= 500 and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            print(f"[API Error {e.code}] {err_body}", file=sys.stderr)
            return {"error": {"code": e.code, "message": err_body}}
        except (urllib.error.URLError, OSError) as e:
            last_err = e
            if attempt < retries:
                print(f"[Retry {attempt+1}] {e}", file=sys.stderr)
                time.sleep(2 ** attempt)
            else:
                print(f"[Network Error] {e}", file=sys.stderr)
                return {"error": {"code": "network", "message": str(e)}}
    return {"error": {"code": "network", "message": str(last_err)}}


def submit_task(key, content_blocks, model=None, ratio="16:9", duration=5,
                generate_audio=True, watermark=False, draft=False,
                resolution=None, return_last_frame=False, service_tier=None):
    """Submit a video generation task. See docs for full parameter reference."""
    body = {
        "model": model or MODEL_STANDARD,
        "content": content_blocks,
        "generate_audio": generate_audio,
        "ratio": ratio,
        "duration": duration,
        "watermark": watermark,
        "draft": draft,
    }
    if resolution:
        body["resolution"] = resolution
    if return_last_frame:
        body["return_last_frame"] = True
    if service_tier:
        body["service_tier"] = service_tier

    return call_api(key, "POST", "/contents/generations/tasks", body)


def query_task(key, task_id):
    return call_api(key, "GET", f"/contents/generations/tasks/{task_id}")


def poll_task(key, task_id, interval=5, timeout=900):
    start = time.time()
    while time.time() - start < timeout:
        result = query_task(key, task_id)
        status = result.get("status", "")
        if status == "succeeded":
            return result
        if status == "failed":
            detail = json.dumps(result, ensure_ascii=False)[:500]
            print(f"[Failed] {detail}", file=sys.stderr)
            return result
        elapsed = time.time() - start
        print(f"[Poll] {status}, {elapsed:.0f}s elapsed")
        time.sleep(interval)
    print("[Timeout] Task did not complete", file=sys.stderr)
    return None


# ---- Content builders ----

def build_content(prompt, images=None, videos=None, audios=None):
    """Build content blocks. Images/videos/audios can be lists of URLs,
    or lists of (url, role) tuples for first_frame/last_frame roles."""
    content = [{"type": "text", "text": prompt}]

    for item in (images or []):
        if isinstance(item, tuple):
            url, role = item
        else:
            url, role = item, "reference_image"
        content.append({
            "type": "image_url",
            "image_url": {"url": url},
            "role": role,
        })

    for item in (videos or []):
        if isinstance(item, tuple):
            url, role = item
        else:
            url, role = item, "reference_video"
        content.append({
            "type": "video_url",
            "video_url": {"url": url},
            "role": role,
        })

    for item in (audios or []):
        if isinstance(item, tuple):
            url, role = item
        else:
            url, role = item, "reference_audio"
        content.append({
            "type": "audio_url",
            "audio_url": {"url": url},
            "role": role,
        })

    return content


# ---- Result helpers ----

def extract_video_url(result):
    content = result.get("content", {})
    if isinstance(content, dict) and content.get("video_url"):
        return content["video_url"]
    import re
    raw = json.dumps(result)
    m = re.search(r'https?://[^\s]+\.mp4[^\s]+', raw)
    return m.group(0) if m else None


def extract_last_frame_url(result):
    """Extract last frame image URL if return_last_frame was used."""
    content = result.get("content", {})
    if isinstance(content, dict) and content.get("last_frame_url"):
        return content["last_frame_url"]
    return None


def format_usage(result):
    usage = result.get("usage", {})
    if usage:
        total = usage.get("total_tokens", 0)
        return f"{total:,} tokens"
    return ""


def download_file(url, path):
    """Download file from URL to local path."""
    with urllib.request.urlopen(url, timeout=120) as resp:
        with open(path, "wb") as f:
            while True:
                chunk = resp.read(8192)
                if not chunk:
                    break
                f.write(chunk)
    size_mb = os.path.getsize(path) / 1024 / 1024
    print(f"[Done] {path} ({size_mb:.1f} MB)")
    return path


# ---- Single job runner ----

def run_one(key, cfg):
    prompt = cfg.get("prompt", "")
    images = cfg.get("image") or cfg.get("images") or []
    videos = cfg.get("video") or cfg.get("videos") or []
    audios = cfg.get("audio") or cfg.get("audios") or []

    # Resolve ratio preset
    raw_ratio = cfg.get("ratio", "16:9")
    ratio = RATIO_PRESETS.get(raw_ratio, raw_ratio)

    # Resolve model
    if cfg.get("fast"):
        model = MODEL_FAST
    else:
        model = cfg.get("model", MODEL_STANDARD)

    duration = cfg.get("duration", 5)
    resolution = cfg.get("resolution")
    return_last_frame = cfg.get("return_last_frame", False)
    service_tier = cfg.get("service_tier")
    draft = cfg.get("draft", False)

    content = build_content(prompt, images, videos, audios)

    # Build info line
    info_parts = [f"duration={duration}s", f"ratio={ratio}"]
    if resolution: info_parts.append(resolution)
    if draft: info_parts.append("draft")
    if model == MODEL_FAST: info_parts.append("fast")
    if return_last_frame: info_parts.append("last_frame")
    if service_tier: info_parts.append(f"tier={service_tier}")

    print(f"[Submit] {prompt[:100]}...")
    result = submit_task(
        key, content,
        model=model, ratio=ratio, duration=duration,
        generate_audio=cfg.get("generate_audio", True),
        watermark=cfg.get("watermark", False),
        draft=draft, resolution=resolution,
        return_last_frame=return_last_frame,
        service_tier=service_tier,
    )

    task_id = result.get("id", "")
    if not task_id:
        detail = json.dumps(result, ensure_ascii=False)[:500]
        print(f"[Error] {detail}", file=sys.stderr)
        return

    print(f"[Task] {task_id}  {'  '.join(info_parts)}")

    final = poll_task(key, task_id, cfg.get("poll", 5), cfg.get("timeout", 900))
    if not final:
        return

    usage = format_usage(final)
    if usage:
        print(f"[Usage] {usage}")

    if cfg.get("json"):
        print(json.dumps(final, indent=2, ensure_ascii=False))
        return

    video_url = extract_video_url(final)
    if video_url:
        output = cfg.get("output", "seedance_output.mp4")
        download_file(video_url, output)

    last_frame_url = extract_last_frame_url(final)
    if last_frame_url:
        lf_output = os.path.splitext(cfg.get("output", "seedance_output.mp4"))[0] + "_lastframe.png"
        download_file(last_frame_url, lf_output)

    if not video_url and not last_frame_url:
        print(f"[Raw] {json.dumps(final, ensure_ascii=False)[:1000]}", file=sys.stderr)


# ---- CLI ----

def main():
    import argparse
    p = argparse.ArgumentParser(
        description="Seedance 2.0 video generation via Volcano Ark API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -p "A cat in a garden"
  %(prog)s -p "Product showcase" --portrait --resolution 1080p -d 10
  %(prog)s -p "test" --fast --draft          # fast model, cheap test
  %(prog)s --query cgt-xxxxxxxxxxx
  %(prog)s --batch jobs.json

Models: doubao-seedance-2-0-260128 (standard) / doubao-seedance-2-0-fast-260128 (fast)
Ratios: 21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive
Resolution: 480p, 720p, 1080p (fast: 480p/720p only)
        """,
    )
    p.add_argument("--prompt", "-p", help="Video generation prompt")
    p.add_argument("--duration", "-d", type=int, default=5, help="Duration in seconds (4-15)")
    p.add_argument("--ratio", default="16:9", help=f"Aspect ratio: {', '.join(sorted(VALID_RATIOS))}")
    p.add_argument("--portrait", action="store_const", dest="ratio", const="9:16", help="9:16 portrait (TikTok/Reels)")
    p.add_argument("--landscape", action="store_const", dest="ratio", const="16:9", help="16:9 landscape (YouTube)")
    p.add_argument("--square", action="store_const", dest="ratio", const="1:1", help="1:1 square (Instagram)")
    p.add_argument("--ultrawide", action="store_const", dest="ratio", const="21:9", help="21:9 cinematic ultrawide")
    p.add_argument("--adaptive", action="store_const", dest="ratio", const="adaptive", help="Auto-match input image ratio")
    p.add_argument("--resolution", choices=VALID_RESOLUTIONS, help="Output resolution (default: 720p)")
    p.add_argument("--fast", action="store_true", help="Use doubao-seedance-2-0-fast (cheaper, faster)")
    p.add_argument("--model", default=MODEL_STANDARD, help="Full model ID override")
    p.add_argument("--image", action="append", help="Reference image URL (repeatable)")
    p.add_argument("--video", action="append", help="Reference video URL (repeatable)")
    p.add_argument("--audio", action="append", help="Reference audio URL (repeatable)")
    p.add_argument("--no-audio", dest="generate_audio", action="store_false", help="Disable audio generation")
    p.add_argument("--watermark", action="store_true", help="Add watermark")
    p.add_argument("--draft", action="store_true", help="Draft mode (faster, cheaper for testing)")
    p.add_argument("--return-last-frame", action="store_true", help="Also download last-frame image")
    p.add_argument("--service-tier", choices=["default", "flex"], help="Service tier (flex = offline inference)")
    p.add_argument("--output", "-o", default="seedance_output.mp4")
    p.add_argument("--timeout", type=int, default=900, help="Max poll time in seconds (default: 900)")
    p.add_argument("--poll", type=int, default=5, help="Poll interval in seconds (default: 5)")
    p.add_argument("--batch", help="JSON batch file")
    p.add_argument("--key", help="API key (or set ARK_API_KEY env var)")
    p.add_argument("--json", action="store_true", help="Output raw JSON instead of downloading")
    p.add_argument("--query", metavar="TASK_ID", help="Query existing task and download if complete")
    args = p.parse_args()

    key = args.key or os.environ.get("ARK_API_KEY", "")
    if not key:
        print("ERROR: Set ARK_API_KEY env var or use --key", file=sys.stderr)
        sys.exit(1)

    # --query mode
    if args.query:
        print(f"[Query] {args.query}")
        result = query_task(key, args.query)
        status = result.get("status", "unknown")
        usage = format_usage(result)
        print(f"  Status: {status}")
        if usage:
            print(f"  Usage:  {usage}")
        if status == "succeeded":
            if not args.json:
                video_url = extract_video_url(result)
                if video_url:
                    download_file(video_url, args.output)
                lf_url = extract_last_frame_url(result)
                if lf_url:
                    lf_out = os.path.splitext(args.output)[0] + "_lastframe.png"
                    download_file(lf_url, lf_out)
            else:
                print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    # Batch mode
    if args.batch:
        if not os.path.exists(args.batch):
            print(f"ERROR: File not found: {args.batch}", file=sys.stderr)
            sys.exit(1)
        with open(args.batch, encoding="utf-8") as f:
            jobs = json.load(f)
        for i, job in enumerate(jobs):
            print(f"\n{'='*40}\n  Job {i+1}/{len(jobs)}\n{'='*40}")
            run_one(key, job)
        return

    # Single job
    if not args.prompt:
        print("ERROR: --prompt is required (or use --batch / --query)", file=sys.stderr)
        sys.exit(1)

    cfg = vars(args)
    cfg["generate_audio"] = args.generate_audio
    run_one(key, cfg)


if __name__ == "__main__":
    main()
