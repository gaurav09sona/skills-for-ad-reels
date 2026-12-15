#!/usr/bin/env python3
"""Higgsfield AI CLI — image, video and lip-sync generation via the official REST API.

Stdlib-only (no pip install needed). Uses the Higgsfield v1 REST API at
https://platform.higgsfield.ai with `hf-api-key` / `hf-secret` headers.
Parameters verified against the official higgsfield-js SDK source.

Credentials (checked in this order):
  HF_CREDENTIALS="KEY_ID:KEY_SECRET"
  HF_API_KEY + HF_API_SECRET

Usage examples:
  python higgsfield.py t2i --prompt "Realistic forest view with mountains at twilight"
  python higgsfield.py t2i --prompt "portrait" --size 1152x2048 --quality 1080p --batch-size 4
  python higgsfield.py i2v --image-url https://example.com/photo.jpg --prompt "slow cinematic zoom in"
  python higgsfield.py i2v --image-url URL --motion "Zoom In:0.8"
  python higgsfield.py speak --image-url https://.../avatar.jpg --audio-url https://.../speech.wav --duration 10
  python higgsfield.py status JOB_SET_ID
  python higgsfield.py styles
  python higgsfield.py motions
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://platform.higgsfield.ai"

TERMINAL_STATUSES = {"completed", "failed", "nsfw", "canceled"}

# Official Soul sizes (src/helpers.ts in higgsfield-js — 13 supported resolutions)
SOUL_SIZES = {
    "2048x1152", "2048x1536", "2016x1344", "1696x960", "1632x1088",  # landscape
    "1152x2048", "1536x2048", "1344x2016", "960x1696", "1088x1632",  # portrait
    "1536x1536", "1536x1152", "1152x1536",                           # square / mixed
}

SEED_MIN, SEED_MAX = 0, 1_000_000  # official seed range


# ---------------------------------------------------------------- credentials

def get_credentials():
    creds = os.environ.get("HF_CREDENTIALS")
    if creds and ":" in creds:
        key, secret = creds.split(":", 1)
        return key.strip(), secret.strip()
    key = os.environ.get("HF_API_KEY")
    secret = os.environ.get("HF_API_SECRET") or os.environ.get("HF_SECRET")
    if key and secret:
        return key, secret
    sys.exit(
        "Missing credentials. Set HF_CREDENTIALS='KEY_ID:KEY_SECRET' "
        "or HF_API_KEY + HF_API_SECRET. Keys are created once at "
        "https://cloud.higgsfield.ai (API Keys page)."
    )


# ---------------------------------------------------------------- http layer

def api_request(method, path, payload=None, timeout=60):
    key, secret = get_credentials()
    url = BASE_URL + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("hf-api-key", key)
    req.add_header("hf-secret", secret)
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    # Cloudflare (error 1010) blocks generic scripting UAs like python-urllib;
    # identify as the official server SDK instead.
    req.add_header("User-Agent", "higgsfield-server-js/2.0")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:500]
        hints = {
            401: "Authentication failed — check HF_API_KEY / HF_SECRET.",
            402: "Not enough credits — top up at cloud.higgsfield.ai.",
            429: "Rate limited — wait and retry with backoff.",
        }
        hint = hints.get(e.code, "")
        # Higgsfield returns 403 (not 402) with {"detail":"Not enough credits"}
        if e.code == 403 and "not enough credits" in body.lower():
            hint = "Not enough credits — top up at cloud.higgsfield.ai."
        sys.exit(f"HTTP {e.code} {method} {path}\n{hint}\n{body}")
    except urllib.error.URLError as e:
        sys.exit(f"Network error calling {url}: {e.reason}")


# ---------------------------------------------------------------- validation

def valid_seed(value):
    """argparse type: seed must be an int in [0, 1_000_000] (SDK seed())."""
    try:
        v = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"seed must be an integer, got {value!r}")
    if not SEED_MIN <= v <= SEED_MAX:
        raise argparse.ArgumentTypeError(
            f"seed must be between {SEED_MIN} and {SEED_MAX}, got {v}")
    return v


def valid_strength(value):
    """argparse type: strength must be a float in [0.0, 1.0] (SDK strength())."""
    try:
        v = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"strength must be a number, got {value!r}")
    if not 0.0 <= v <= 1.0:
        raise argparse.ArgumentTypeError(f"strength must be between 0.0 and 1.0, got {v}")
    return v


def valid_size(value):
    """argparse type: width_and_height must be one of the 13 official Soul sizes."""
    if value not in SOUL_SIZES:
        raise argparse.ArgumentTypeError(
            f"invalid size {value!r}. Supported: {', '.join(sorted(SOUL_SIZES))}")
    return value


# ---------------------------------------------------------------- job helpers

def submit_and_poll(path, params, args):
    payload = {"params": params}
    if args.webhook:
        # SDK webhook() requires both url and secret (sent as X-Webhook-Secret-Key)
        payload["webhook"] = {"url": args.webhook, "secret": args.webhook_secret or ""}

    job_set = api_request("POST", path, payload)
    job_set_id = job_set.get("id")
    print(f"Job set submitted: {job_set_id}")

    if args.no_poll:
        print(json.dumps(job_set, indent=2, ensure_ascii=False))
        print("Polling disabled. Check later with: python higgsfield.py status " + str(job_set_id))
        return

    deadline = time.time() + args.timeout
    while time.time() < deadline:
        time.sleep(args.poll_interval)
        job_set = api_request("GET", f"/v1/job-sets/{job_set_id}")
        statuses = {j.get("status") for j in job_set.get("jobs", [])}
        print(f"  status: {', '.join(sorted(statuses)) or 'unknown'}")
        if statuses and statuses <= TERMINAL_STATUSES:
            break
    else:
        sys.exit(f"Timed out after {args.timeout}s. Job set id: {job_set_id} — "
                 f"check later with `status`.")

    handle_results(job_set, args)


def media_extension(media, url):
    """Pick a file extension from the result's declared type, falling back to the URL."""
    ext = os.path.splitext(url.split("?")[0])[1]
    if ext:
        return ext
    media_type = (media.get("type") or "").lower()
    if "video" in media_type:
        return ".mp4"
    if "audio" in media_type:
        return ".wav"
    return ".jpg"


def handle_results(job_set, args):
    out_dir = Path(args.out)
    failed = False
    for i, job in enumerate(job_set.get("jobs", [])):
        status = job.get("status")
        if status != "completed":
            print(f"Job {i}: {status} (no result; credits are refunded on failed/nsfw)")
            failed = True
            continue
        results = job.get("results") or {}
        for variant in ("raw", "min"):
            media = results.get(variant)
            if not media or not media.get("url"):
                continue
            if variant == "min" and not args.thumbs:
                continue
            url = media["url"]
            ext = media_extension(media, url)
            out_dir.mkdir(parents=True, exist_ok=True)
            dest = out_dir / f"higgsfield_{job_set['id']}_{i}_{variant}{ext}"
            print(f"Downloading {variant}: {url}")
            urllib.request.urlretrieve(url, dest)
            print(f"Saved: {dest}")
    if failed and not any(j.get("status") == "completed" for j in job_set.get("jobs", [])):
        sys.exit(1)


def resolve_motion(spec):
    """Parse 'NAME_OR_ID:strength' and resolve the motion UUID via GET /v1/motions.

    Accepts either a motion UUID or its display name (e.g. 'Zoom In'), matched
    case-insensitively. The API requires the UUID, not the name.
    """
    name, _, raw_strength = spec.rpartition(":")
    if not name:  # no ':' found — whole spec is the name/id
        name = raw_strength
        raw_strength = ""
    name = name.strip()
    if not name:
        sys.exit(f"Invalid --motion value: {spec!r}")

    motions = api_request("GET", "/v1/motions")
    items = motions if isinstance(motions, list) else motions.get("items", [])
    motion_id = None
    for m in items:
        if m.get("id") == name:
            motion_id = m["id"]
            break
    if motion_id is None:
        by_name = {str(m.get("name", "")).lower(): m.get("id") for m in items}
        motion_id = by_name.get(name.lower())
    if motion_id is None:
        sample = ", ".join(str(m.get("name")) for m in items[:10])
        sys.exit(f"Unknown motion {name!r}. Run `motions` to list presets. Sample: {sample} ...")

    motion = {"id": motion_id}
    if raw_strength:
        try:
            s = float(raw_strength)
        except ValueError:
            sys.exit(f"Invalid motion strength in {spec!r} — use 'name:0.8'")
        if not 0.0 <= s <= 1.0:
            sys.exit(f"Motion strength must be between 0.0 and 1.0, got {s}")
        motion["strength"] = s
    return motion


# ---------------------------------------------------------------- commands

def cmd_t2i(args):
    params = {
        "prompt": args.prompt,
        "width_and_height": args.size,
        "quality": args.quality,
        "batch_size": args.batch_size,
        "enhance_prompt": args.enhance,
    }
    if args.seed is not None:
        params["seed"] = args.seed
    if args.style_id:
        params["style_id"] = args.style_id
        params["style_strength"] = args.style_strength
    if args.image_url:
        params["image_reference"] = {"type": "image_url", "image_url": args.image_url}
    if args.character_id:
        params["custom_reference_id"] = args.character_id
        params["custom_reference_strength"] = args.style_strength
    submit_and_poll("/v1/text2image/soul", params, args)


def cmd_i2v(args):
    params = {
        "model": args.model,
        "prompt": args.prompt,
        "input_images": [{"type": "image_url", "image_url": args.image_url}],
    }
    if args.motion:
        params["motions"] = [resolve_motion(m) for m in args.motion]
    if args.duration:
        params["duration"] = args.duration
    if args.aspect_ratio:
        params["aspect_ratio"] = args.aspect_ratio
    if args.seed is not None:
        params["seed"] = args.seed
    submit_and_poll("/v1/image2video/dop", params, args)


def cmd_speak(args):
    params = {
        "input_image": {"type": "image_url", "image_url": args.image_url},
        "input_audio": {"type": "audio_url", "audio_url": args.audio_url},
        "prompt": args.prompt,
        "quality": args.quality,
        "duration": args.duration,
    }
    submit_and_poll("/v1/speak/higgsfield", params, args)


def cmd_status(args):
    job_set = api_request("GET", f"/v1/job-sets/{args.job_set_id}")
    print(json.dumps(job_set, indent=2, ensure_ascii=False))
    statuses = {j.get("status") for j in job_set.get("jobs", [])}
    if statuses and statuses <= TERMINAL_STATUSES:
        handle_results(job_set, args)


def cmd_styles(args):
    styles = api_request("GET", "/v1/text2image/soul-styles")
    print(json.dumps(styles, indent=2, ensure_ascii=False))


def cmd_motions(args):
    motions = api_request("GET", "/v1/motions")
    print(json.dumps(motions, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------- argparse

def main():
    p = argparse.ArgumentParser(description="Higgsfield AI CLI (image / video / speak)")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("--out", default="higgsfield_outputs",
                        help="Output directory for downloaded media (default: higgsfield_outputs)")
        sp.add_argument("--no-poll", action="store_true", help="Submit and exit without polling")
        sp.add_argument("--timeout", type=int, default=600, help="Polling timeout in seconds")
        sp.add_argument("--poll-interval", type=int, default=5)
        sp.add_argument("--webhook", help="Webhook URL for completion callback")
        sp.add_argument("--webhook-secret", default="",
                        help="Webhook secret (sent as X-Webhook-Secret-Key)")
        sp.add_argument("--thumbs", action="store_true", help="Also download 'min' thumbnails")

    t2i = sub.add_parser("t2i", help="Text-to-image (Soul)")
    t2i.add_argument("--prompt", required=True)
    t2i.add_argument("--size", type=valid_size, default="1696x960",
                     help="One of the 13 official Soul sizes, e.g. 1696x960 (default), "
                          "1152x2048, 1536x1536")
    t2i.add_argument("--quality", choices=["720p", "1080p"], default="1080p")
    t2i.add_argument("--batch-size", type=int, default=1, choices=[1, 4],
                     help="1 or 4 images (official BatchSize values)")
    t2i.add_argument("--enhance", action="store_true", help="Let Higgsfield enhance the prompt")
    t2i.add_argument("--seed", type=valid_seed, help=f"Integer {SEED_MIN}–{SEED_MAX}")
    t2i.add_argument("--style-id", help="Soul style id (see `styles` command)")
    t2i.add_argument("--style-strength", type=valid_strength, default=1.0)
    t2i.add_argument("--image-url", help="Reference image URL (style/composition reference)")
    t2i.add_argument("--character-id", help="SoulId (custom character reference)")
    common(t2i)
    t2i.set_defaults(func=cmd_t2i)

    i2v = sub.add_parser("i2v", help="Image-to-video (DoP)")
    i2v.add_argument("--image-url", required=True, help="Publicly reachable image URL to animate")
    i2v.add_argument("--prompt", default="", help="Motion / camera description")
    i2v.add_argument("--model", default="dop-turbo",
                     choices=["dop-lite", "dop-turbo", "dop-standard"])
    i2v.add_argument("--motion", action="append",
                     help="Motion preset as 'name-or-id:strength' (see `motions`); repeatable")
    i2v.add_argument("--duration", type=int, help="Seconds")
    i2v.add_argument("--aspect-ratio", help="e.g. 16:9, 9:16, 1:1")
    i2v.add_argument("--seed", type=valid_seed, help=f"Integer {SEED_MIN}–{SEED_MAX}")
    common(i2v)
    i2v.set_defaults(func=cmd_i2v)

    speak = sub.add_parser("speak", help="Speech-to-video lip-sync (Speak v2)")
    speak.add_argument("--image-url", required=True, help="Avatar/portrait image URL")
    speak.add_argument("--audio-url", required=True, help="Speech audio URL (WAV only)")
    speak.add_argument("--prompt", default="", help="Delivery style, e.g. 'professional presentation'")
    speak.add_argument("--quality", default="mid", choices=["mid", "high"],
                       help="'mid' (faster) or 'high' (best) — official SpeakVideoQuality values")
    speak.add_argument("--duration", type=int, default=5, choices=[5, 10, 15],
                       help="Video length in seconds: 5, 10 or 15 (official SpeakDuration values)")
    common(speak)
    speak.set_defaults(func=cmd_speak)

    status = sub.add_parser("status", help="Check/download a job set by id")
    status.add_argument("job_set_id")
    status.add_argument("--out", default="higgsfield_outputs")
    status.add_argument("--thumbs", action="store_true")
    status.set_defaults(func=cmd_status)

    styles = sub.add_parser("styles", help="List Soul style presets (ids for t2i --style-id)")
    styles.set_defaults(func=cmd_styles)

    motions = sub.add_parser("motions", help="List DoP motion presets (ids for i2v --motion)")
    motions.set_defaults(func=cmd_motions)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
