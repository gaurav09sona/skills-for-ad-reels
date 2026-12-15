#!/usr/bin/env python3
"""Social reel -> transcript -> summary, in one command.

Handles a short social video (Instagram reel, TikTok, YouTube Short, X video) or a local file:
  download (yt-dlp, cookie-aware) -> transcribe (Whisper) -> summarize (Gemini Flash / claude -p).

Usage:
    python3 social-reel-transcribe.py "<url-or-local-path>" [--title T] [--pdf] [--json]

Environment (all optional, feature-gating):
    GEMINI_API_KEY            summary via Gemini Flash (falls back to `claude -p` on PATH)
    OPENAI_API_KEY            transcription via OpenAI Whisper API (falls back to local whisper CLI)
    SCRAPECREATORS_API_KEY    Instagram without cookies (api.scrapecreators.com)
    INSTAGRAM_COOKIES         path to a Netscape cookie file for yt-dlp Instagram fallback
    TIKTOK_COOKIES            path to a Netscape cookie file for TikTok

Exit codes: 0 ok, 2 download/cookie failure, 3 transcription failure / too long.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import httpx

GEMINI_MODEL = "gemini-flash-latest"
OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
SC_KEY = os.environ.get("SCRAPECREATORS_API_KEY", "").strip()
SC_BASE = "https://api.scrapecreators.com"


def log(msg: str) -> None:
    print(f"[reel] {msg}", file=sys.stderr, flush=True)


def local_media(path: str, tmp: str, title: str) -> dict:
    """A video/audio file already on disk: extract audio."""
    out = {"title": title or Path(path).stem, "duration": 0, "audio": None, "error": None}
    try:
        p = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
                            "-of", "csv=p=0", path], capture_output=True, text=True, timeout=30)
        out["duration"] = int(float(p.stdout.strip() or 0))
    except Exception:
        pass
    audio = os.path.join(tmp, "audio.mp3")
    try:
        subprocess.run(["ffmpeg", "-i", path, "-vn", "-ar", "16000", "-ac", "1",
                        "-b:a", "64k", "-y", audio], capture_output=True, timeout=180)
    except Exception as e:
        out["error"] = f"audio extraction failed: {e}"
        return out
    if os.path.exists(audio) and os.path.getsize(audio) > 1000:
        out["audio"] = audio
    else:
        out["error"] = "No audio track found in the file."
    return out


def platform_of(url: str) -> str:
    if os.path.exists(url):
        return "upload"
    u = url.lower()
    if "instagram.com" in u:
        return "instagram"
    if "tiktok.com" in u:
        return "tiktok"
    if "youtube.com" in u or "youtu.be" in u:
        return "youtube"
    if "x.com" in u or "twitter.com" in u:
        return "x"
    return "unknown"


def cookie_args(platform: str) -> list:
    """Return yt-dlp cookie args: a cookie file if configured, else browser fallback."""
    env = {"instagram": "INSTAGRAM_COOKIES", "tiktok": "TIKTOK_COOKIES"}.get(platform)
    cf = os.environ.get(env, "") if env else ""
    if cf and os.path.exists(cf) and os.path.getsize(cf) > 0:
        return ["--cookies", cf]
    # Fallback: pull from a logged-in Chrome profile on this machine.
    return ["--cookies-from-browser", "chrome"]


def sc_instagram(url: str, tmp: str) -> dict:
    """Instagram via ScrapeCreators (no cookie needed).

    Returns the same shape as download() plus an optional pre-made 'transcript'.
    'error' is set only when nothing usable came back (caller then falls back to yt-dlp).
    """
    out = {"title": "", "duration": 0, "audio": None, "transcript": "", "error": None}
    headers = {"x-api-key": SC_KEY}

    # 1) Post metadata: caption/title, duration, direct CDN video URL.
    video_url = ""
    try:
        r = httpx.get(f"{SC_BASE}/v1/instagram/post", headers=headers,
                      params={"url": url}, timeout=60.0)
        media = (r.json() or {}).get("data", {}).get("xdt_shortcode_media", {}) or {}
        video_url = media.get("video_url") or ""
        out["duration"] = int(media.get("video_duration") or 0)
        edges = (media.get("edge_media_to_caption") or {}).get("edges") or []
        caption = edges[0]["node"].get("text", "") if edges else ""
        owner = (media.get("owner") or {}).get("username", "")
        title = caption.strip().splitlines()[0][:120] if caption.strip() else ""
        out["title"] = (f"@{owner}: {title}" if owner and title else title or
                        (f"@{owner} reel" if owner else ""))
    except Exception as e:
        log(f"scrapecreators post metadata failed: {e}")

    # 2) Ready-made transcript (covers most reels; skips Whisper entirely).
    try:
        r = httpx.get(f"{SC_BASE}/v2/instagram/media/transcript", headers=headers,
                      params={"url": url}, timeout=90.0)
        data = r.json() or {}
        parts = [t.get("text", "") for t in data.get("transcripts") or []]
        out["transcript"] = "\n".join(p for p in parts if p).strip()
        if data.get("credits_remaining") is not None:
            log(f"scrapecreators credits remaining: {data['credits_remaining']}")
    except Exception as e:
        log(f"scrapecreators transcript failed: {e}")

    if out["transcript"]:
        return out

    # 3) No transcript -> pull the CDN video and hand audio to Whisper.
    if video_url:
        video_path = os.path.join(tmp, "video.mp4")
        try:
            with httpx.stream("GET", video_url, timeout=120.0) as r, open(video_path, "wb") as f:
                for chunk in r.iter_bytes():
                    f.write(chunk)
            audio = os.path.join(tmp, "audio.mp3")
            subprocess.run(["ffmpeg", "-i", video_path, "-vn", "-ar", "16000", "-ac", "1",
                            "-b:a", "64k", "-y", audio], capture_output=True, timeout=120)
            if os.path.exists(audio) and os.path.getsize(audio) > 1000:
                out["audio"] = audio
                return out
        except Exception as e:
            log(f"CDN video download failed: {e}")

    if out["title"]:
        # Metadata but no audio/transcript (e.g. photo post) — surface that honestly.
        out["error"] = "ScrapeCreators returned no transcript and no downloadable video (photo post or gated media)."
    else:
        out["error"] = "ScrapeCreators could not fetch this Instagram URL."
    return out


def download(url: str, platform: str, tmp: str) -> dict:
    out = {"title": "", "duration": 0, "audio": None, "error": None}
    audio_base = os.path.join(tmp, "audio")
    cmd = [
        "yt-dlp", "--no-update",
        "--extract-audio", "--audio-format", "mp3", "--audio-quality", "5",
        "--write-info-json", "--no-playlist", "--max-filesize", "150M",
        "-o", audio_base + ".%(ext)s",
    ]
    if platform in ("instagram", "tiktok"):
        cmd += cookie_args(platform)
    cmd.append(url)

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        out["error"] = "Download timed out (>180s)."
        return out

    if proc.returncode != 0:
        err = proc.stderr or ""
        if "empty media response" in err or "login" in err.lower() or "cookies" in err.lower():
            out["error"] = (
                "This platform requires a logged-in session. Point INSTAGRAM_COOKIES / "
                "TIKTOK_COOKIES at a valid Netscape cookie file, or log into the platform "
                "in Chrome on this machine."
            )
        elif "Private" in err or "unavailable" in err:
            out["error"] = "Video is private or unavailable."
        else:
            out["error"] = f"Download failed: {err[:200]}"
        return out

    info_files = list(Path(tmp).glob("*.info.json"))
    if info_files:
        try:
            info = json.loads(info_files[0].read_text())
            out["title"] = info.get("title") or info.get("description", "")[:120] or ""
            out["duration"] = int(info.get("duration") or 0)
        except Exception:
            pass

    audio = [f for f in Path(tmp).glob("audio.*") if f.suffix != ".json"]
    if not audio:
        out["error"] = "No audio produced from download."
        return out
    out["audio"] = str(audio[0])
    return out


def transcribe(audio_path: str, tmp: str) -> str:
    """OpenAI Whisper API first (fast), local whisper CLI fallback."""
    # Compress for the 25MB API limit.
    mp3 = os.path.join(tmp, "c.mp3")
    try:
        subprocess.run(
            ["ffmpeg", "-i", audio_path, "-ar", "16000", "-ac", "1", "-b:a", "64k", "-y", mp3],
            capture_output=True, timeout=90,
        )
        if not os.path.exists(mp3):
            mp3 = audio_path
    except Exception:
        mp3 = audio_path

    if OPENAI_KEY:
        try:
            with open(mp3, "rb") as f:
                r = httpx.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {OPENAI_KEY}"},
                    files={"file": ("audio.mp3", f, "audio/mpeg")},
                    data={"model": "whisper-1", "response_format": "text"},
                    timeout=180.0,
                )
            if r.status_code == 200 and r.text.strip():
                return r.text.strip()
            log(f"OpenAI whisper HTTP {r.status_code}; falling back to local")
        except Exception as e:
            log(f"OpenAI whisper failed ({e}); falling back to local")

    # Local whisper CLI (turbo).
    try:
        subprocess.run(
            ["whisper", mp3, "--model", "turbo", "--output_format", "txt",
             "--output_dir", tmp, "--language", "en"],
            capture_output=True, timeout=600,
        )
        txts = list(Path(tmp).glob("*.txt"))
        if txts:
            return txts[0].read_text().strip()
    except Exception as e:
        log(f"local whisper failed: {e}")
    return ""


def summarize(transcript: str, title: str, platform: str, url: str) -> str:
    if not transcript:
        return ""
    prompt = (
        f"Summarize this {platform} video transcript into a clean knowledge base entry.\n\n"
        f"Title: {title}\nURL: {url}\n\n"
        "Rules:\n- Extract the KEY insights, advice, strategies, or information\n"
        "- Bullet points for main takeaways\n- Concise but keep important details\n"
        "- Preserve actionable steps if educational\n- Include specific numbers, names, facts\n\n"
        f"Transcript:\n{transcript[:12000]}"
    )
    if GEMINI_KEY:
        try:
            r = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
                params={"key": GEMINI_KEY},
                json={"contents": [{"parts": [{"text": prompt}]}],
                      "generationConfig": {"maxOutputTokens": 2048,
                                           "thinkingConfig": {"thinkingBudget": 0}}},
                timeout=60.0,
            )
            parts = (r.json().get("candidates") or [{}])[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            if text:
                return text
            log(f"gemini summarize empty (HTTP {r.status_code}); falling back to claude -p")
        except Exception as e:
            log(f"gemini summarize failed ({e}); falling back to claude -p")
    try:
        proc = subprocess.run(["claude", "-p", "--model", "claude-haiku-4-5-20251001"],
                              input=prompt, capture_output=True, text=True, timeout=180)
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
        log(f"claude -p summarize failed: rc={proc.returncode} {proc.stderr[:120]}")
    except Exception as e:
        log(f"claude -p summarize failed: {e}")
    return ""


def _md_to_html(text: str) -> str:
    """Minimal markdown -> HTML for summary bullets/headers (no external dep required)."""
    try:
        import markdown as _m
        return _m.markdown(text or "", extensions=["extra", "sane_lists"])
    except Exception:
        # Fallback: escape + preserve line breaks.
        import html as _h
        return "<p>" + _h.escape(text or "").replace("\n", "<br>") + "</p>"


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def make_pdf(title: str, summary: str, transcript: str, url: str, platform: str, out_dir: Path) -> str:
    """Render a clean PDF via Chrome headless. Returns the output path or ''."""
    if not os.path.exists(CHROME):
        log("Chrome not found; cannot make PDF")
        return ""
    import html as _h
    out_dir.mkdir(parents=True, exist_ok=True)

    def slug(s: str) -> str:
        return "".join(c if c.isalnum() or c in "-_" else "_" for c in (s or "")).strip("_")

    safe = slug((title or platform).replace(" ", "_"))[:60] or platform
    src_id = slug(url.rstrip("/").split("/")[-1])[:24] or platform
    base = f"{safe}-{src_id}"
    html_path = out_dir / f"{base}.html"
    pdf_path = out_dir / f"{base}.pdf"

    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    @page {{ margin: 22mm 18mm; }}
    body {{ font: 15px/1.6 -apple-system, 'Helvetica Neue', Arial, sans-serif; color: #1a1a1a; }}
    h1 {{ font-size: 24px; line-height: 1.25; margin: 0 0 4px; }}
    .meta {{ color: #666; font-size: 12px; margin-bottom: 20px; }}
    .meta a {{ color: #6366F1; text-decoration: none; word-break: break-all; }}
    h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: .5px; color: #6366F1;
          border-bottom: 1px solid #eee; padding-bottom: 4px; margin: 26px 0 12px; }}
    .summary ul {{ margin: 0 0 0 18px; padding: 0; }}
    .summary li {{ margin-bottom: 6px; }}
    .transcript {{ white-space: pre-wrap; font-size: 13px; color: #333; }}
    </style></head><body>
    <h1>{_h.escape(title or 'Reel transcript')}</h1>
    <div class="meta">{platform.title()} &middot; <a href="{_h.escape(url)}">{_h.escape(url)}</a></div>
    <h2>Summary</h2>
    <div class="summary">{_md_to_html(summary) or '<p>(no summary)</p>'}</div>
    <h2>Full Transcript</h2>
    <div class="transcript">{_h.escape(transcript or '')}</div>
    </body></html>"""
    html_path.write_text(doc)

    try:
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
             f"--print-to-pdf={pdf_path}", f"file://{html_path}"],
            capture_output=True, timeout=60,
        )
        if pdf_path.exists() and pdf_path.stat().st_size > 1000:
            return str(pdf_path)
        log("Chrome produced no PDF")
    except Exception as e:
        log(f"PDF render failed: {e}")
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url", help="social video URL, or a local video/audio file path")
    ap.add_argument("--title", default="", help="title override")
    ap.add_argument("--pdf", action="store_true", help="also render a PDF of the transcript+summary")
    ap.add_argument("--pdf-dir", default=str(Path.home() / "reel-pdfs"), help="where to write PDFs")
    ap.add_argument("--json", action="store_true", help="emit result as JSON on stdout")
    args = ap.parse_args()

    platform = platform_of(args.url)
    log(f"platform={platform} url={args.url[:80]}")

    with tempfile.TemporaryDirectory() as tmp:
        transcript = ""
        dl = None
        if platform == "upload":
            dl = local_media(args.url, tmp, args.title)
        elif platform == "instagram" and SC_KEY:
            dl = sc_instagram(args.url, tmp)
            if dl["error"]:
                log(f"scrapecreators path failed ({dl['error']}); trying yt-dlp fallback")
                dl = None
            else:
                transcript = dl.get("transcript", "")
        if dl is None:
            dl = download(args.url, platform, tmp)
        if dl["error"]:
            result = {"ok": False, "stage": "download", "error": dl["error"], "platform": platform}
            print(json.dumps(result) if args.json else f"DOWNLOAD FAILED: {dl['error']}")
            return 2

        if dl["duration"] and dl["duration"] > 1200:
            result = {"ok": False, "stage": "duration",
                      "error": f"Clip is {dl['duration']}s (>20 min). This tool is for short "
                               "social reels; use the full video-comprehension pipeline for long videos.",
                      "platform": platform, "title": dl["title"]}
            print(json.dumps(result) if args.json else f"TOO LONG: {result['error']}")
            return 3

        if transcript:
            log(f"'{dl['title'][:60]}' ({dl['duration']}s); transcript via ScrapeCreators")
        else:
            log(f"downloaded '{dl['title'][:60]}' ({dl['duration']}s); transcribing")
            transcript = transcribe(dl["audio"], tmp)
        if not transcript:
            result = {"ok": False, "stage": "transcribe",
                      "error": "No transcript produced (silent or ASR failed).",
                      "platform": platform, "title": dl["title"]}
            print(json.dumps(result) if args.json else "TRANSCRIBE FAILED: no transcript")
            return 3

        log(f"transcript {len(transcript)} chars; summarizing")
        summary = summarize(transcript, dl["title"], platform, args.url)

        pdf_path = ""
        if args.pdf:
            pdf_path = make_pdf(dl["title"], summary, transcript, args.url, platform, Path(args.pdf_dir))
            log(f"pdf={pdf_path or 'FAILED'}")

        result = {
            "ok": True, "platform": platform, "title": dl["title"],
            "duration": dl["duration"], "transcript_chars": len(transcript),
            "summary": summary, "transcript": transcript,
            "pdf": pdf_path,
        }
        if args.json:
            print(json.dumps(result))
        else:
            print(f"TITLE: {dl['title']}")
            if pdf_path:
                print(f"PDF: {pdf_path}")
            print()
            print(summary or transcript[:2000])
        return 0


if __name__ == "__main__":
    sys.exit(main())
