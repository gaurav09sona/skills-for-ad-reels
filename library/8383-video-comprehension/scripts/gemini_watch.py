#!/usr/bin/env python3
"""
Gemini video understanding -- watches every second of a video.

Usage: python3 gemini_watch.py <video_path> <output_path> <video_title> [business_context]
Requires: GEMINI_API_KEY env var (or a key file at ~/.gemini_api_key), pip install google-genai
"""
import os
import sys
import time
from pathlib import Path


def load_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    key_path = Path.home() / ".gemini_api_key"
    if key_path.exists():
        return key_path.read_text().strip()
    print("[ERROR] Set GEMINI_API_KEY or put your key in ~/.gemini_api_key")
    sys.exit(1)


def main():
    if len(sys.argv) < 4:
        print("Usage: gemini_watch.py <video_path> <output_path> <video_title> [business_context]")
        sys.exit(1)

    video_path = sys.argv[1]
    output_path = sys.argv[2]
    video_title = sys.argv[3]
    business_context = sys.argv[4] if len(sys.argv) > 4 else ""

    from google import genai
    client = genai.Client(api_key=load_key())

    size_mb = Path(video_path).stat().st_size / 1024**2
    print(f"[GEMINI] Uploading {video_path} ({size_mb:.0f}MB)...")

    file_ref = client.files.upload(file=video_path, config={"mime_type": "video/mp4"})
    print(f"[GEMINI] Upload complete: {file_ref.name}, state={file_ref.state}")

    # Wait for ACTIVE
    waited = 0
    while file_ref.state.name == "PROCESSING" and waited < 900:
        time.sleep(5)
        waited += 5
        file_ref = client.files.get(name=file_ref.name)
        if waited % 60 == 0:
            print(f"[GEMINI] Processing... ({waited}s)")

    if file_ref.state.name != "ACTIVE":
        print(f"[GEMINI] FAILED: state={file_ref.state} after {waited}s")
        sys.exit(1)

    print(f"[GEMINI] File ACTIVE after {waited}s. Analyzing...")

    biz = ""
    if business_context:
        biz = f"""

## BUSINESS CONTEXT (Apply every insight to this business)
{business_context}

For EVERY framework or insight, explain SPECIFICALLY how it applies to this business.
Include specific pricing recommendations, product features to build, and strategies to deploy."""

    prompt = f"""Watch this ENTIRE video carefully. This is "{video_title}".

You MUST analyze EVERY SINGLE MINUTE. Do NOT skip, skim, or summarize loosely.
Be as thorough as if you were taking notes to teach this material to someone else.

## 1. EXECUTIVE SUMMARY
10-15 key takeaways (be thorough, not brief)

## 2. DETAILED CHAPTER BREAKDOWN
Break into logical chapters/sections. For EACH: title, timestamp range, detailed content summary, key quotes.

## 3. ALL FRAMEWORKS AND MODELS
Every framework, model, matrix, or system taught. Include exact structure (rows/columns if matrix, steps if process). Include all math/numbers.

## 4. KEY QUOTES (Verbatim)
15-20 of the most important quotes word-for-word.

## 5. VISUAL CONTENT
Describe every slide, whiteboard drawing, or on-screen graphic. Include exact numbers, formulas, diagrams.

## 6. EXAMPLES AND CASE STUDIES
Every real-world example or case study. Include specific numbers and outcomes.

## 7. ACTIONABLE STEPS
Every specific action item or assignment. Numbered, priority order.
{biz}
## 8. KNOWLEDGE TEST (10 Questions)
10 challenging multiple-choice questions testing deep comprehension. Include correct answers and explanations.

Be EXHAUSTIVE. This analysis should be so thorough that someone reading it would know this material as well as watching the entire video."""

    # Try primary model, then fallbacks. MIN_CHARS enforces the quality gate
    # (~10KB per segment) so a truncated/junk response never passes as success.
    # 3.5 Flash primary (newest generation); 3.1 Pro Preview is the top Pro-tier
    # fallback (no 3.5 Pro exists yet as of 2026-07), then 2.5 Pro.
    models_to_try = ["gemini-3.5-flash", "gemini-3.1-pro-preview", "gemini-2.5-pro"]
    MIN_CHARS = 10_000
    success = False

    for model in models_to_try:
        try:
            print(f"[GEMINI] Analyzing with {model}...")
            response = client.models.generate_content(
                model=model,
                contents=[file_ref, prompt],
            )
            text = response.text if response else None
            if text and len(text) >= MIN_CHARS:
                Path(output_path).write_text(text)
                print(f"[GEMINI] Analysis complete: {len(text)} chars -> {output_path}")
                success = True
                break
            elif text:
                print(f"[GEMINI] Response from {model} too short ({len(text)} chars < {MIN_CHARS}); trying next model")
            else:
                print(f"[GEMINI] Empty response from {model}")
        except Exception as e:
            print(f"[GEMINI] {model} failed: {str(e)[:200]}")

    # Cleanup uploaded file
    try:
        client.files.delete(name=file_ref.name)
        print("[GEMINI] Cleaned up uploaded file")
    except Exception:
        pass

    if not success:
        print("[GEMINI] All models failed or returned unusable output")
        sys.exit(1)


if __name__ == "__main__":
    main()
