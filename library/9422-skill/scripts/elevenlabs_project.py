#!/usr/bin/env python3
"""Generate and time all ElevenLabs narration for an explainer project."""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io"
RIVER_ID = "SAz9YHcvj6GT2YYXdXww"
ZH_LANGUAGE_HINTS = {"zh", "zh-cn", "zh-tw", "chinese", "mandarin", "中文", "普通话", "国语"}


def load_env(project: Path) -> None:
    env_file = project / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def request_json(url: str, key: str) -> dict:
    request = urllib.request.Request(url, headers={"xi-api-key": key, "accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def list_voices(key: str) -> list[dict]:
    voices = []
    cursor = None
    while True:
        query = {"page_size": "100"}
        if cursor:
            query["next_page_token"] = cursor
        data = request_json(f"{API}/v2/voices?{urllib.parse.urlencode(query)}", key)
        voices.extend(data.get("voices", []))
        cursor = data.get("next_page_token")
        if not cursor:
            return voices


def voice_score(voice: dict) -> int:
    labels = voice.get("labels") or {}
    haystack = " ".join([
        str(voice.get("name", "")), str(voice.get("description", "")),
        str(voice.get("category", "")), *[str(v) for v in labels.values()],
    ]).lower()
    score = 0
    for needle, points in (
        ("chinese", 80), ("mandarin", 80), ("中文", 80), ("普通话", 80),
        ("narrat", 24), ("professional", 18), ("warm", 14), ("clear", 12),
        ("calm", 10), ("middle aged", 6), ("young", 3),
    ):
        if needle in haystack:
            score += points
    if str(voice.get("category", "")).lower() in {"cloned", "generated", "professional"}:
        score += 8
    return score


def is_chinese_project(plan: dict) -> bool:
    language = str(plan.get("language", "")).strip().lower()
    if language.startswith("zh") or language in ZH_LANGUAGE_HINTS:
        return True
    sample = " ".join(str(scene.get("narration", "")) for scene in plan.get("scenes", [])[:3])
    return bool(re.search(r"[\u4e00-\u9fff]", sample))


def is_chinese_voice(voice: dict) -> bool:
    labels = voice.get("labels") or {}
    fields = [
        voice.get("name", ""),
        voice.get("description", ""),
        voice.get("category", ""),
        *labels.values(),
    ]
    haystack = " ".join(str(value) for value in fields).lower()
    return any(hint in haystack for hint in ZH_LANGUAGE_HINTS)


def candidates(voices: list[dict], requested: str | None, *, require_chinese: bool, allow_cross_language: bool) -> list[dict]:
    if requested and requested != "auto":
        exact = [v for v in voices if v.get("voice_id") == requested or v.get("name", "").lower() == requested.lower()]
        if not exact:
            raise SystemExit(f"Voice not found in this account: {requested}")
        if require_chinese and not allow_cross_language and not is_chinese_voice(exact[0]):
            raise SystemExit(
                "This is a Chinese project, but the requested voice is not labeled as Chinese/Mandarin. "
                "Choose a Chinese voice or pass --allow-cross-language-voice explicitly."
            )
        return exact
    pool = [v for v in voices if is_chinese_voice(v)] if require_chinese and not allow_cross_language else list(voices)
    ranked = sorted(pool, key=lambda v: (-voice_score(v), v.get("name", "")))
    if not ranked and require_chinese and not allow_cross_language:
        raise SystemExit(
            "No Chinese/Mandarin voice is available in this ElevenLabs account. "
            "Add or enable a Chinese voice, then rerun voice generation."
        )
    if (not require_chinese or allow_cross_language) and not any(v.get("voice_id") == RIVER_ID for v in ranked):
        ranked.append({"voice_id": RIVER_ID, "name": "River", "labels": {"language": "multilingual"}})
    return ranked


def synthesize(key: str, voice_id: str, text: str, model_id: str) -> bytes:
    body = json.dumps({
        "text": text,
        "model_id": model_id,
        "voice_settings": {"stability": 0.48, "similarity_boost": 0.78, "style": 0.18, "use_speaker_boost": True},
    }).encode("utf-8")
    request = urllib.request.Request(
        f"{API}/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
        data=body,
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())


def chunks(text: str) -> list[str]:
    if len(re.sub(r"\s", "", text)) <= 24:
        return [text.strip()]
    result = [s.strip() for s in re.split(r"(?<=[，。！？；,.!?;])", text) if s.strip()]
    return result or [text]


def captions(text: str, seconds: float) -> list[dict]:
    parts = chunks(text)
    weights = [max(1, len(re.sub(r"\W", "", p))) for p in parts]
    total, cursor, output = sum(weights), 0.0, []
    for index, (part, weight) in enumerate(zip(parts, weights)):
        end = seconds if index == len(parts) - 1 else cursor + seconds * weight / total
        output.append({"text": part, "startMs": round(cursor * 1000), "endMs": round(end * 1000), "timestampMs": None, "confidence": None})
        cursor = end
    return output


def friendly_http_error(error: urllib.error.HTTPError) -> str:
    try:
        detail = error.read().decode("utf-8", errors="replace")[:500]
    except Exception:
        detail = ""
    if error.code == 401:
        return "ElevenLabs rejected the key. Create a restricted key with Text-to-Speech and Voices Read permissions."
    if error.code == 402:
        return "This voice or request is unavailable on the current ElevenLabs plan."
    if error.code == 429:
        return "ElevenLabs rate limit reached. Wait briefly and run the same command again."
    return f"ElevenLabs HTTP {error.code}: {detail}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--auto-voice", action="store_true")
    parser.add_argument("--voice", help="Voice ID or exact account voice name")
    parser.add_argument("--list-voices", action="store_true")
    parser.add_argument("--sample-voices", action="store_true", help="generate samples from the top ranked voices")
    parser.add_argument("--sample-text", default="你好，我们用一分钟，把这件事讲清楚。")
    parser.add_argument("--sample-count", type=int, default=3)
    parser.add_argument("--allow-cross-language-voice", action="store_true", help="allow a non-Chinese voice for Chinese narration; never use by default")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    project = args.project.resolve()
    plan_path = project / "src" / "generated" / "plan.json"
    if not plan_path.exists():
        raise SystemExit(f"Missing plan: {plan_path}")
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    require_chinese = is_chinese_project(plan)
    requested = "auto" if args.auto_voice else (args.voice or plan.get("voice", {}).get("voiceId", "auto"))
    if args.dry_run:
        print(json.dumps({"project": str(project), "scenes": len(plan["scenes"]), "voice": requested, "model": plan.get("voice", {}).get("modelId", "eleven_multilingual_v2")}, ensure_ascii=False, indent=2))
        return
    load_env(project)
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise SystemExit("ElevenLabs is not configured. Add ELEVENLABS_API_KEY to the project .env; never paste it into chat or commit it.")
    try:
        voices = list_voices(key)
    except urllib.error.HTTPError as error:
        raise SystemExit(friendly_http_error(error)) from error
    if args.list_voices:
        for voice in sorted(voices, key=lambda v: (-voice_score(v), v.get("name", ""))):
            print(f"{voice.get('name', 'Unnamed')}\t{voice.get('voice_id')}\tscore={voice_score(voice)}\t{voice.get('labels', {})}")
        return
    ranked = candidates(
        voices,
        requested,
        require_chinese=require_chinese,
        allow_cross_language=args.allow_cross_language_voice,
    )
    if args.sample_voices:
        sample_dir = project / "public" / "voice-samples"
        sample_dir.mkdir(parents=True, exist_ok=True)
        made = 0
        for voice in ranked:
            if made >= max(1, min(args.sample_count, 5)):
                break
            try:
                audio = synthesize(key, voice["voice_id"], args.sample_text, plan.get("voice", {}).get("modelId", "eleven_multilingual_v2"))
            except urllib.error.HTTPError as error:
                if error.code == 402:
                    continue
                raise SystemExit(friendly_http_error(error)) from error
            safe_name = re.sub(r"[^A-Za-z0-9_-]+", "-", voice.get("name", "voice")).strip("-") or "voice"
            path = sample_dir / f"{made + 1:02d}-{safe_name}.mp3"
            path.write_bytes(audio)
            print(f"{path.name}\t{voice.get('name', '')}\t{voice['voice_id']}")
            made += 1
        if made == 0:
            raise SystemExit("No usable voice was available for samples on the current account.")
        return
    chosen = None
    audio_dir = project / "public" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    model_id = plan.get("voice", {}).get("modelId", "eleven_multilingual_v2")
    audio_by_scene: dict[str, bytes] = {}
    for voice in ranked:
        trial_audio: dict[str, bytes] = {}
        try:
            for scene in plan["scenes"]:
                trial_audio[scene["id"]] = synthesize(key, voice["voice_id"], scene["narration"], model_id)
        except urllib.error.HTTPError as error:
            if error.code == 402 and requested == "auto":
                print(f"Voice unavailable on this plan, trying next: {voice.get('name', voice['voice_id'])}")
                continue
            raise SystemExit(f"Voice {voice.get('name', voice['voice_id'])}: {friendly_http_error(error)}") from error
        chosen = voice
        audio_by_scene = trial_audio
        break
    if chosen is None:
        if require_chinese and not args.allow_cross_language_voice:
            raise SystemExit(
                "No usable Chinese/Mandarin ElevenLabs voice was available for this account and plan. "
                "The script intentionally did not fall back to an English voice."
            )
        raise SystemExit("No usable ElevenLabs voice was available for this account and plan.")
    caption_map = {}
    for scene_index, scene in enumerate(plan["scenes"]):
        audio_path = audio_dir / f"{scene['id']}.mp3"
        audio_path.write_bytes(audio_by_scene[scene["id"]])
        seconds = duration(audio_path)
        scene["audio"] = f"audio/{scene['id']}.mp3"
        scene["audioDurationSeconds"] = round(seconds, 3)
        scene["durationInFrames"] = max(1, round((seconds + 0.6) * plan["fps"]))
        caption_map[scene["id"]] = captions(scene.get("caption") or scene["narration"], seconds)
        print(f"[{scene_index + 1}/{len(plan['scenes'])}] {scene['id']} {seconds:.2f}s")
    plan.setdefault("voice", {})
    plan["voice"].update({"provider": "elevenlabs", "voiceId": chosen["voice_id"], "voiceName": chosen.get("name", ""), "modelId": model_id})
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (plan_path.parent / "captions.json").write_text(json.dumps(caption_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Voice: {chosen.get('name', '')} ({chosen['voice_id']})")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
