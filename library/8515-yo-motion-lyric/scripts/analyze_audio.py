"""Zero-input audio analyzer for the `yo-motion-lyric` Agent Skill.

Automatically extracts from any audio file (no title, artist, or lyrics required):
1. Exact duration (seconds), 60fps total frame count, BPM, percussive beats,
   and harmonic vocal phrase onsets (librosa HPSS).
2. Optional song recognition (gracefully skipped if offline or unrecognized):
   - Layer 1: Embedded ID3/audio tags + embedded cover art (mutagen)
   - Layer 2: Audio fingerprinting for title, artist, and cover URL (shazamio, free/no API key)
   - Layer 3: Official lyrics lookup to guide spelling accuracy (lrclib.net, free/no API key)
3. Automatic lyric transcription + word-level timestamps (faster-whisper).
4. If the track is an extreme remix, mashup, unreleased original, or offline
   (not reliably recognized), sets `recognized: false`, `title: null`, `artist: null`
   so the video cleanly omits song title & artist chrome while still animating the lyrics.

Usage:
    python analyze_audio.py <audio_path> <output_json> [--cover-out public/cover.jpg] [--lyrics "..."] [--language id]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from typing import Any

import librosa
import numpy as np


def _clean_tag(val: Any) -> str | None:
    if val is None:
        return None
    if isinstance(val, (list, tuple)):
        val = val[0] if val else None
    if val is None:
        return None
    text = str(val).strip()
    if not text:
        return None
    lowered = text.lower()
    if lowered in {"unknown", "unknown artist", "unknown title", "track", "audio", "untitled"}:
        return None
    return text


def extract_embedded_metadata(audio_path: str, cover_out: str | None) -> dict[str, Any]:
    """Layer 1: Read embedded ID3/MP4/FLAC tags and optional embedded cover artwork."""
    result: dict[str, Any] = {"title": None, "artist": None, "coverSaved": False, "source": None}
    try:
        from mutagen import File as MutagenFile
    except ImportError:
        return result

    try:
        audio = MutagenFile(audio_path, easy=True)
        if audio is not None:
            title = _clean_tag(audio.get("title"))
            artist = _clean_tag(audio.get("artist"))
            if title and artist:
                result["title"] = title
                result["artist"] = artist
                result["source"] = "tags"

        if cover_out:
            raw = MutagenFile(audio_path, easy=False)
            if raw is not None and getattr(raw, "tags", None):
                for key, tag in raw.tags.items():
                    if str(key).startswith("APIC") and getattr(tag, "data", None):
                        os.makedirs(os.path.dirname(os.path.abspath(cover_out)), exist_ok=True)
                        with open(cover_out, "wb") as f:
                            f.write(tag.data)
                        result["coverSaved"] = True
                        break
    except Exception as exc:
        print(f"[info] Metadata read skipped: {exc}", file=sys.stderr)

    return result


async def _shazam_recognize_async(audio_path: str) -> dict[str, Any]:
    from shazamio import Shazam

    shazam = Shazam()
    data = await shazam.recognize(audio_path)
    track = data.get("track") if isinstance(data, dict) else None
    if not isinstance(track, dict):
        return {}
    title = _clean_tag(track.get("title"))
    artist = _clean_tag(track.get("subtitle"))
    images = track.get("images") if isinstance(track.get("images"), dict) else {}
    cover_url = images.get("coverarthq") or images.get("coverart")
    return {"title": title, "artist": artist, "coverUrl": cover_url}


def recognize_with_shazam(audio_path: str, cover_out: str | None) -> dict[str, Any]:
    """Layer 2: Free audio fingerprinting via shazamio (gracefully skipped if missing/offline)."""
    result: dict[str, Any] = {"title": None, "artist": None, "coverSaved": False, "source": None}
    try:
        import shazamio  # noqa: F401
    except ImportError:
        return result

    try:
        info = asyncio.run(_shazam_recognize_async(audio_path))
        if info.get("title") and info.get("artist"):
            result["title"] = info["title"]
            result["artist"] = info["artist"]
            result["source"] = "shazam"
            cover_url = info.get("coverUrl")
            if cover_out and cover_url and not os.path.exists(cover_out):
                try:
                    os.makedirs(os.path.dirname(os.path.abspath(cover_out)), exist_ok=True)
                    req = urllib.request.Request(
                        cover_url, headers={"User-Agent": "yo-motion-lyric-skill/1.0"}
                    )
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        with open(cover_out, "wb") as f:
                            f.write(resp.read())
                    result["coverSaved"] = True
                except Exception:
                    pass
    except Exception as exc:
        print(f"[info] Shazam recognition unavailable or no match: {exc}", file=sys.stderr)

    return result


def fetch_official_lyrics_lrclib(title: str, artist: str) -> dict[str, str | None]:
    """Layer 3: Free official lyrics lookup from lrclib.net (no API key)."""
    try:
        query = urllib.parse.urlencode({"track_name": title, "artist_name": artist})
        url = f"https://lrclib.net/api/get?{query}"
        req = urllib.request.Request(
            url, headers={"User-Agent": "yo-motion-lyric-skill/1.0 (https://github.com)"}
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        plain = data.get("plainLyrics")
        synced = data.get("syncedLyrics")
        if plain or synced:
            return {"plainLyrics": plain, "syncedLyrics": synced}
    except Exception:
        pass

    try:
        query = urllib.parse.urlencode({"q": f"{artist} {title}"})
        url = f"https://lrclib.net/api/search?{query}"
        req = urllib.request.Request(
            url, headers={"User-Agent": "yo-motion-lyric-skill/1.0 (https://github.com)"}
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            items = json.loads(resp.read().decode("utf-8"))
        if isinstance(items, list) and items:
            first = items[0]
            return {
                "plainLyrics": first.get("plainLyrics"),
                "syncedLyrics": first.get("syncedLyrics"),
            }
    except Exception:
        pass

    return {"plainLyrics": None, "syncedLyrics": None}


def extract_beats_and_bpm(y: np.ndarray, sr: int) -> tuple[float, list[float]]:
    _, y_perc = librosa.effects.hpss(y)
    onset_env = librosa.onset.onset_strength(y=y_perc, sr=sr, fmax=4000)

    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)
    bpm = float(np.asarray(tempo).reshape(-1)[0]) if np.size(tempo) > 0 else 120.0

    onset_frames = librosa.onset.onset_detect(
        onset_envelope=onset_env,
        sr=sr,
        backtrack=False,
        delta=0.05,
        wait=5,
    )

    candidate_frames = np.unique(np.concatenate([onset_frames, beat_frames]))
    if len(candidate_frames) == 0:
        return round(bpm, 2), []

    strengths = onset_env[candidate_frames]
    threshold = float(np.percentile(strengths, 65))
    strong = [
        (float(librosa.frames_to_time(int(f), sr=sr)), float(s))
        for f, s in zip(candidate_frames, strengths)
        if s >= threshold
    ]
    strong.sort(key=lambda x: x[0])

    deduped: list[tuple[float, float]] = []
    for t, s in strong:
        if not deduped or (t - deduped[-1][0]) >= 0.18:
            deduped.append((t, s))
        elif s > deduped[-1][1]:
            deduped[-1] = (t, s)

    return round(bpm, 2), [round(t, 3) for t, _ in deduped]


def extract_harmonic_onsets(y: np.ndarray, sr: int) -> list[float]:
    """Detect vocal/melodic phrase onset peaks in the harmonic band (150-3500 Hz)."""
    y_harm, _ = librosa.effects.hpss(y)
    onset_env = librosa.onset.onset_strength(y=y_harm, sr=sr, fmin=150, fmax=3500)
    frames = librosa.onset.onset_detect(
        onset_envelope=onset_env,
        sr=sr,
        backtrack=True,
        delta=0.08,
        wait=8,
    )
    return [round(float(librosa.frames_to_time(int(f), sr=sr)), 3) for f in frames]


def transcribe_words(
    audio_16k: np.ndarray,
    language: str | None,
    initial_prompt: str | None,
    model_size: str,
) -> tuple[str | None, list[dict[str, Any]]]:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "[warn] faster-whisper not installed; skipping automatic word transcription.",
            file=sys.stderr,
        )
        return None, []

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio_16k,
        language=language or None,
        word_timestamps=True,
        vad_filter=False,
        initial_prompt=initial_prompt or None,
    )

    detected_lang = getattr(info, "language", None)
    words: list[dict[str, Any]] = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            text = w.word.strip()
            if not text:
                continue
            words.append(
                {
                    "word": text,
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                }
            )
    return detected_lang, words


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Zero-input audio analyzer for yo-motion-lyric videos."
    )
    parser.add_argument("audio_path", help="Path to input audio file (e.g. public/audio.mp3)")
    parser.add_argument("output_json", help="Path to write timing.json")
    parser.add_argument(
        "--cover-out",
        default="",
        help="Optional path to save auto-extracted/fetched cover image (e.g. public/cover.jpg)",
    )
    parser.add_argument("--lyrics", default="", help="Optional user-supplied lyrics hint")
    parser.add_argument("--language", default="", help="Optional ISO language code (auto-detected if omitted)")
    parser.add_argument("--whisper-model", default="small", help="faster-whisper model size (default: small)")
    parser.add_argument("--skip-recognize", action="store_true", help="Skip online Shazam & LRCLIB lookup")
    parser.add_argument("--skip-whisper", action="store_true", help="Skip Whisper word transcription")
    args = parser.parse_args()

    cover_out = args.cover_out or None

    # Layer 1 & 2: Auto-recognize title, artist, and optional cover art
    meta = extract_embedded_metadata(args.audio_path, cover_out)
    if not (meta["title"] and meta["artist"]) and not args.skip_recognize:
        shazam_meta = recognize_with_shazam(args.audio_path, cover_out)
        if shazam_meta["title"] and shazam_meta["artist"]:
            meta = shazam_meta

    recognized = bool(meta["title"] and meta["artist"])

    # Layer 3: Fetch official lyrics when recognized to sharpen Whisper spelling accuracy
    official_lyrics: str | None = None
    if recognized and not args.skip_recognize and not args.lyrics:
        lrc = fetch_official_lyrics_lrclib(meta["title"], meta["artist"])
        official_lyrics = lrc.get("plainLyrics")

    # Compact prompt for Whisper (first ~900 chars of lyrics hint)
    whisper_prompt: str | None = None
    if args.lyrics:
        whisper_prompt = args.lyrics.strip()[:900]
    elif official_lyrics:
        compact = re.sub(r"\s+", " ", official_lyrics).strip()
        whisper_prompt = compact[:900]

    # Audio rhythm + vocal onset analysis
    y, sr = librosa.load(args.audio_path, sr=22050, mono=True)
    duration = round(float(librosa.get_duration(y=y, sr=sr)), 3)
    bpm, beats = extract_beats_and_bpm(y, sr)
    vocal_onsets = extract_harmonic_onsets(y, sr)

    detected_lang: str | None = args.language or None
    words: list[dict[str, Any]] = []
    if not args.skip_whisper:
        y_16k = librosa.resample(y, orig_sr=sr, target_sr=16000)
        detected_lang, words = transcribe_words(
            y_16k,
            language=args.language or None,
            initial_prompt=whisper_prompt,
            model_size=args.whisper_model,
        )

    transcript = " ".join(w["word"] for w in words).strip()

    payload = {
        "recognized": recognized,
        "title": meta["title"] if recognized else None,
        "artist": meta["artist"] if recognized else None,
        "recognitionSource": meta["source"] if recognized else None,
        "coverExtracted": bool(meta.get("coverSaved")),
        "language": detected_lang,
        "durationInSeconds": duration,
        "fps": 60,
        "totalFrames": round(duration * 60),
        "bpm": bpm,
        "beats": beats,
        "vocalOnsets": vocal_onsets,
        "transcript": transcript,
        "officialLyrics": official_lyrics,
        "words": words,
    }

    out_dir = os.path.dirname(os.path.abspath(args.output_json))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"Duration: {duration}s ({payload['totalFrames']} frames @ 60fps) | BPM: {bpm}")
    if recognized:
        print(f"Recognized ({meta['source']}): {meta['title']} — {meta['artist']}")
    else:
        print("Recognized: false (remix/mashup/unreleased/offline -> omit title & artist in video UI)")
    print(f"Language: {detected_lang or 'unknown'} | Words: {len(words)} | Beats: {len(beats)}")
    if transcript:
        print(f"Transcript: {transcript}")
    for idx, w in enumerate(words):
        print(f"  [{idx:02d}] {w['start']:6.3f} -> {w['end']:6.3f} : {w['word']}")
    print(f"Saved {args.output_json}")


if __name__ == "__main__":
    main()
