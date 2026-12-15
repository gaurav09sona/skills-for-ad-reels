#!/usr/bin/env python3
"""Initialize, conform and render an all-code bilingual landscape film."""

import argparse
import itertools
import json
import math
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

SKILL = Path(__file__).resolve().parents[1]
SHARED = SKILL.parent / "bilingual-3d-shorts" / "remotion"
LANGUAGES = ("en", "ta")
FPS = 30
PREROLL = 6


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def initialize(project):
    project.mkdir(parents=True, exist_ok=True)
    renderer = project / "code-long"
    if renderer.exists() or (project / "film.json").exists():
        raise ValueError("code-long or film.json already exists in this project")
    if not (SHARED / "node_modules" / ".bin" / "remotion").exists():
        raise ValueError(f"Install the workspace Remotion dependencies in {SHARED}")
    shutil.copytree(SKILL / "scaffold", renderer / "src")
    for name in ("package.json", "tsconfig.json", "remotion.config.ts"):
        shutil.copy2(SHARED / name, renderer / name)
    (renderer / "node_modules").symlink_to(SHARED / "node_modules", target_is_directory=True)
    write_json(project / "film.json", {
        "chapters": {"C1": {"en": "The first chapter", "ta": "முதல் அத்தியாயம்"}},
        "beats": [{"id": "B01", "chapter": "C1", "shots": [
            {"scene": "stage", "weight": 2},
            {"scene": "diagram", "weight": 1},
        ]}],
        "end": {"en": "Thanks for watching", "ta": "பார்த்ததற்கு நன்றி"},
    })
    print(renderer)


def localized(value):
    return all(isinstance(value.get(lang), str) and value[lang].strip() for lang in LANGUAGES)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def plan(project):
    data = read_json(project / "film.json")
    require(localized(data["end"]), "end needs English and Tamil")
    require(bool(data["beats"]), "film must contain beats")
    ids = []
    chapters = []
    for beat in data["beats"]:
        ids.append(beat["id"])
        chapters.append(beat["chapter"])
        require(beat["chapter"] in data["chapters"] and localized(data["chapters"][beat["chapter"]]),
                f"{beat['id']} has no bilingual chapter title")
        require(bool(beat["shots"]), f"{beat['id']} needs shots")
        for shot in beat["shots"]:
            require(bool(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]*", shot["scene"])), "invalid scene key")
            weight = shot.get("weight", 1)
            require(math.isfinite(weight) and weight > 0, "shot weight must be positive and finite")
            if shot["scene"] == "card" or "text" in shot:
                require(localized(shot.get("text", {})), "shot text needs English and Tamil")
    require(len(ids) == len(set(ids)), "duplicate beat ID")
    runs = [chapter for chapter, _ in itertools.groupby(chapters)]
    require(len(runs) == len(set(runs)), "each chapter must be contiguous")
    return data


def frame(seconds):
    return round(seconds * FPS)


def audio_duration(voice):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
        "stream=duration", "-of", "default=nokey=1:noprint_wrappers=1", str(voice),
    ], text=True).strip()
    return float(result)


def subtitles(words, voice_end):
    chunks = []
    for word in words:
        new_chunk = (not chunks or len(chunks[-1]) >= 5
                     or word["start"] - chunks[-1][-1]["end"] > 12
                     or chunks[-1][-1]["text"].endswith((".", "?", "!", "।"))
                     or sum(len(item["text"]) + 1 for item in chunks[-1]) + len(word["text"]) > 46)
        if not chunks or (new_chunk and word["start"] > chunks[-1][0]["start"]):
            chunks.append([])
        chunks[-1].append(word)
    cues = []
    for index, chunk in enumerate(chunks):
        next_start = chunks[index + 1][0]["start"] if index + 1 < len(chunks) else voice_end
        end = min(next_start, chunk[-1]["end"] + 9)
        if end > chunk[0]["start"]:
            cues.append({"start": chunk[0]["start"], "end": end, "words": chunk})
    return cues


def conform(project, data, language):
    audio = project / "audio" / language
    voice = audio / "vo.mp3"
    timing = read_json(audio / "words.json")
    duration = audio_duration(voice)
    require(math.isfinite(duration) and duration > 0, f"{language} voice has no finite duration")
    require(abs(timing["duration"] - duration) < .15, f"{language} duration differs from timing sidecar")
    beat_times = timing["beats"]
    require([b["id"] for b in data["beats"]] == [b["id"] for b in beat_times],
            f"{language} voice beat IDs and order must match film.json")
    terminal = PREROLL + math.ceil(duration * FPS)
    starts = [0] + [PREROLL + frame(b["start"]) for b in beat_times[1:]] + [terminal]
    ordered = [b["start"] for b in beat_times]
    require(0 <= ordered[0] and all(a < b for a, b in zip(ordered, ordered[1:]))
            and ordered[-1] < duration, f"{language} beat starts are outside the narration or out of order")

    shots = []
    chapters = []
    for beat, start, end in zip(data["beats"], starts, starts[1:]):
        if not chapters or chapters[-1]["id"] != beat["chapter"]:
            chapters.append({"id": beat["chapter"], "start": start,
                             "title": data["chapters"][beat["chapter"]][language]})
        weights = [shot.get("weight", 1) for shot in beat["shots"]]
        edges = [start] + [
            start + round((end - start) * total / sum(weights))
            for total in list(itertools.accumulate(weights))[:-1]
        ] + [end]
        for shot, left, right in zip(beat["shots"], edges, edges[1:]):
            require(left < right, f"{language} {beat['id']} has a shot with zero frames")
            shots.append({"start": left, "end": right, **{key: shot[key] for key in ("scene", "text") if key in shot}})
    words = []
    last = 0
    for word in timing["words"]:
        start = PREROLL + frame(word["start"])
        end = min(terminal, max(start + 1, PREROLL + frame(word["end"])))
        require(0 <= word["start"] <= word["end"] and last <= start < terminal
                and word["end"] <= duration + .08 and word["text"].strip(),
                f"{language} malformed word timing near frame {start}")
        words.append({"text": word["text"], "start": start, "end": end})
        last = start
    require(bool(words), f"{language} word timing is empty")
    shots.append({"start": terminal, "end": terminal + 75, "scene": "card", "text": data["end"]})
    return {"locale": language, "frames": terminal + 75, "preroll": PREROLL,
            "voice": voice.relative_to(project).as_posix(), "shots": shots, "chapters": chapters,
            "cues": subtitles(words, terminal)}


def clock(seconds, decimal=False):
    if decimal:
        hours, remainder = divmod(round(seconds * 1000), 3600000)
        minutes, remainder = divmod(remainder, 60000)
        whole, fraction = divmod(remainder, 1000)
        return f"{hours:02}:{minutes:02}:{whole:02},{fraction:03}"
    hours, remainder = divmod(int(seconds), 3600)
    minutes, whole = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{whole:02}" if hours else f"{minutes:02}:{whole:02}"


def render(project, timelines, preview_range):
    renderer = project / "code-long"
    final = project / "final"
    final.mkdir(exist_ok=True)
    for timeline in timelines:
        language = timeline["locale"]
        props = renderer / f"timeline_{language}.json"
        suffix = f"_f{preview_range.replace('-', '_')}" if preview_range else ""
        output = final / f"{project.name}_{language}{suffix}.mp4"
        if preview_range:
            start, end = map(int, preview_range.split("-"))
            require(0 <= start <= end < timeline["frames"], f"{language} preview frame range is outside the film")
        with TemporaryDirectory(prefix=".encode-", dir=final) as staging:
            raw = Path(staging) / "picture.mp4"
            master = Path(staging) / "master.mp4"
            public = Path(staging) / "narration"
            local_voice = public / timeline["voice"]
            local_voice.parent.mkdir(parents=True)
            shutil.copy2(project / "audio" / timeline["voice"], local_voice)
            command = [str(renderer / "node_modules" / ".bin" / "remotion"), "render",
                       "src/entry.tsx", "CodeAnimationLong", str(raw), f"--props={props}",
                       f"--public-dir={public}", "--codec=h264", "--audio-codec=aac",
                       "--image-format=png", "--concurrency=2", "--timeout=120000", "--log=warn"]
            # Only narration assets are served. The artist source never depends on image files.
            if preview_range:
                command += [f"--frames={preview_range}", "--scale=0.5"]
            subprocess.run(command, cwd=renderer, check=True)
            if preview_range:
                raw.replace(output)
                print(output)
                continue
            subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-i", str(raw),
                            "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                            "-movflags", "+faststart", str(master)], check=True)
            verify(master, timeline["frames"])
            master.replace(output)
        print(output)


def verify(path, frames):
    result = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path),
    ], text=True))
    by_type = {stream["codec_type"]: stream for stream in result["streams"]}
    video = by_type.get("video", {})
    require(video.get("codec_name") == "h264" and (video.get("width"), video.get("height")) == (1920, 1080)
            and video.get("avg_frame_rate") == "30/1" and int(video.get("nb_frames", 0)) == frames
            and abs(float(video["duration"]) - frames / FPS) < .002,
            f"{path.name} has unexpected video dimensions, codec or frame clock")
    audio = by_type.get("audio", {})
    require(audio.get("codec_name") == "aac" and abs(float(audio["duration"]) - frames / FPS) < .08,
            f"{path.name} has unexpected audio timing or codec")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("init", "timeline", "render", "verify"))
    parser.add_argument("project", type=Path)
    parser.add_argument("--lang", choices=LANGUAGES, action="append")
    parser.add_argument("--frames", help="inclusive range such as 90-239 for a 540p render check")
    args = parser.parse_args()
    project = args.project.resolve()
    try:
        if args.command == "init":
            initialize(project)
            return
        if args.frames and (args.command != "render" or not re.fullmatch(r"\d+-\d+", args.frames)):
            raise ValueError("--frames needs a render range such as 90-239")
        data = plan(project)
        timelines = [conform(project, data, lang) for lang in args.lang or LANGUAGES]
        final = project / "final"
        final.mkdir(exist_ok=True)
        for tl in timelines:
            language = tl["locale"]
            if args.command == "verify":
                verify(final / f"{project.name}_{language}.mp4", tl["frames"])
                print(f"{language} verified")
                continue
            tl["voice"] = str(Path(tl["voice"]).relative_to("audio"))
            write_json(project / "code-long" / f"timeline_{language}.json", tl)
            srt = []
            for number, cue in enumerate(tl["cues"], 1):
                text = " ".join(word["text"] for word in cue["words"])
                srt += [str(number), f"{clock(cue['start']/FPS, True)} --> {clock(cue['end']/FPS, True)}", text, ""]
            (final / f"{project.name}_{language}.srt").write_text("\n".join(srt) + "\n", encoding="utf-8")
            chapters = [f"{clock(c['start']/FPS)} {c['title']}" for c in tl["chapters"]]
            (final / f"chapters_{language}.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")
            print(f"{language} · {tl['frames']} frames · {len(tl['shots'])} shots")
        if args.command == "render":
            render(project, timelines, args.frames)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
