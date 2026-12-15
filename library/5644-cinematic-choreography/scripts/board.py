"""Build a local inspection board, reopen its edit list or render the selected beats."""

import argparse
import base64
import mimetypes
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def ffmpeg(*args):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *args], check=True
    )


def probe(path):
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    duration = float(video.get("duration") or info["format"]["duration"])
    if not 0 < duration < math.inf:
        raise ValueError("Expected a finite video")
    rotation = next(
        (
            s.get("rotation", 0)
            for s in video.get("side_data_list", [])
            if "rotation" in s
        ),
        0,
    )
    w, h = video["width"], video["height"]
    if rotation % 180:
        w, h = h, w
    return dict(
        duration=duration,
        width=w,
        height=h,
        audioCodec=next(
            (s["codec_name"] for s in info["streams"] if s["codec_type"] == "audio"),
            None,
        ),
        audio=any(s["codec_type"] == "audio" for s in info["streams"]),
    )


def inspect(path, media, threshold):
    filters = f"blackdetect=d=0.25:pix_th=0.10,freezedetect=n=-50dB:d=0.8,select='gt(scene,{threshold})',showinfo"
    args = ["ffmpeg", "-nostdin", "-nostats", "-i", str(path), "-vf", filters]
    if media["audio"]:
        args += ["-af", "silencedetect=noise=-42dB:d=0.35"]
    log = subprocess.run(
        args + ["-f", "null", "-"], check=True, capture_output=True, text=True
    ).stderr
    cuts = [float(v) for v in re.findall(r"pts_time:\s*([\d.]+)", log)]
    gaps = []
    for kind in ("black", "freeze", "silence"):
        start = None
        for event, value in re.findall(kind + r"_(start|end)[:=]\s*([\d.]+)", log):
            if event == "start":
                start = float(value)
            elif start is not None:
                gaps.append(dict(kind=kind, start=start, end=float(value)))
                start = None
        if start is not None:
            gaps.append(dict(kind=kind, start=start, end=media["duration"]))
    return cuts, gaps


def transcript(file, sha):
    if not file:
        return []
    data = json.loads(file.read_text())
    if (data.get("exportSha256") or data.get("assetSha256")) != sha:
        raise ValueError("Transcript belongs to another source")
    scale = 240000 if "assetSha256" in data else 1
    rows = data.get("speech", data.get("words", []))
    if not rows:
        raise ValueError("No timed words found")
    words = []
    for row in rows:
        start, end = row["start"] / scale, row["end"] / scale
        if not 0 <= start <= end < math.inf or (words and start < words[-1]["start"]):
            raise ValueError("Invalid transcript timing")
        words.append(
            dict(
                start=start,
                end=end,
                text=row.get("text") or row.get("words"),
                review=bool(row.get("review")),
            )
        )
    return words


def analyze(args):
    path = args.video.resolve()
    info = probe(path)
    sha = digest(path)
    words = transcript(args.transcript, sha)
    cuts, gaps = inspect(path, info, args.threshold)
    entries = []
    if args.review:
        review = json.loads(args.review.read_text())
        if review["exportSha256"] != sha:
            raise ValueError("Scene manifest belongs to another film")
        entries = review["entries"]
        cuts = [e["startFrame"] / review["film"]["fps"] for e in entries[1:]]
    bounds = [0]
    for t in sorted(cuts):
        if t - bounds[-1] >= 0.12 and info["duration"] - t >= 0.12:
            bounds.append(t)
    # Split long uninterrupted takes at phrase pauses. Keep visual cuts authoritative.
    for previous, following in [] if entries else zip(words, words[1:]):
        if following["start"] - previous["end"] < 0.45:
            continue
        t = (previous["end"] + following["start"]) / 2
        if min(abs(t - edge) for edge in [*bounds, info["duration"]]) > 1.5:
            bounds.append(t)
    bounds.sort()
    bounds.append(info["duration"])
    beats = []
    for i, (start, end) in enumerate(zip(bounds, bounds[1:])):
        tags = [x["kind"] for x in gaps if x["start"] < end and x["end"] > start]
        speech = [
            w["text"] for w in words if start <= (w["start"] + w["end"]) / 2 < end
        ]
        beats.append(
            dict(
                id=f"b{i + 1:03}",
                start=start,
                end=end,
                flags=tags,
                keep=True,
                label=" ".join(speech) or f"Shot {i + 1}",
                role="",
                direction="",
                replacement="",
            )
        )
    if entries:
        if len(entries) != len(beats):
            raise ValueError("Scene boundaries do not match the film")
        for beat, entry in zip(beats, entries):
            shot = entry["shot"]
            beat["label"] = shot["intent"]
            beat["shot"] = shot["id"]
            beat["actors"] = [
                a["id"] for a in shot["actors"] if a["kind"] in ("performer", "model")
            ]
            if len(beat["actors"]) == 1:
                beat["role"] = beat["actors"][0]
    board = dict(
        version=1,
        sha256=sha,
        source="original" + path.suffix.lower(),
        media=info,
        words=words,
        beats=beats,
        cuts=cuts,
        signals=gaps,
        cast={},
        captions=False,
        revision=1,
    )
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(path, out / board["source"])
    ffmpeg(
        "-i",
        path,
        "-map",
        "0:v:0",
        "-map",
        "0:a:0?",
        "-vf",
        "scale='min(iw,960)':-2",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "19",
        "-c:a",
        "aac",
        "-movflags",
        "+faststart",
        out / "preview.mp4",
    )
    for beat in beats:
        ffmpeg(
            "-ss",
            str((beat["start"] + beat["end"]) / 2),
            "-i",
            path,
            "-frames:v",
            "1",
            "-vf",
            "scale=160:-2",
            out / (beat["id"] + ".jpg"),
        )
    (out / "board.json").write_text(json.dumps(board, indent=2))
    publish(out, board)
    print(len(beats), "beats", len(words), "words")


def html(root, board, standalone=False):
    media = {}
    if standalone:
        files = {"preview.mp4"}
        for beat in board["beats"]:
            files.add(beat["id"].split("_")[0] + ".jpg")
            if beat["replacement"]:
                files.add(beat["replacement"])
        for name in files:
            path = local(root, name)
            mime = mimetypes.guess_type(name)[0]
            if mime not in (
                "image/jpeg",
                "video/mp4",
                "video/webm",
                "video/quicktime",
                "video/x-m4v",
            ):
                raise ValueError("Unsupported preview format")
            media[name] = (
                "data:"
                + mime
                + ";base64,"
                + base64.b64encode(path.read_bytes()).decode()
            )
    template = Path(__file__).with_name("board.html").read_text()
    assets = json.dumps(media, ensure_ascii=True).replace("<", r"\u003c")
    payload = json.dumps(board, ensure_ascii=True).replace("<", r"\u003c")
    return template.replace("MEDIA_PAYLOAD", assets, 1).replace(
        "BOARD_PAYLOAD", payload, 1
    )


def publish(root, board):
    with tempfile.NamedTemporaryFile(mode="w", dir=root, delete=False) as f:
        f.write(html(root, board))
    Path(f.name).replace(root / "index.html")


def local(root, name):
    if (
        not name
        or Path(name).name != name
        or (root / name).resolve().parent != root.resolve()
    ):
        raise ValueError("Use a media file beside board.json")
    return root / name


def validate(root, board):
    original = json.loads((root / "board.json").read_text())
    for key in ("sha256", "media", "source", "version", "signals", "cuts"):
        if board[key] != original[key]:
            raise ValueError("Mismatched board: " + key)
    if digest(local(root, board["source"])) != board["sha256"]:
        raise ValueError("Original has changed")
    if not isinstance(board["captions"], bool) or len(board["words"]) != len(
        original["words"]
    ):
        raise ValueError("Invalid caption edit")
    for edited, word in zip(board["words"], original["words"]):
        if (
            not isinstance(edited["text"], str)
            or edited["start"] != word["start"]
            or edited["end"] != word["end"]
        ):
            raise ValueError("Transcript timing changed")
    last = 0
    ids = set()
    for b in board["beats"]:
        if b["id"] in ids or not re.fullmatch("[a-zA-Z0-9_-]+", b["id"]):
            raise ValueError("Invalid beat identity")
        ids.add(b["id"])
        if not isinstance(b["keep"], bool) or not all(
            isinstance(b[k], str) for k in ("label", "direction", "role", "replacement")
        ):
            raise ValueError("Invalid beat properties")
        if not b["replacement"]:
            b.pop("takeReview", None)
        else:
            take = local(root, b["replacement"])
            review = b.get("takeReview")
            if review and (
                not isinstance(review, dict)
                or review != review_key(board, b, review.get("sha256"))
                or not take.is_file()
                or digest(take) != review.get("sha256")
            ):
                b.pop("takeReview", None)
        if not last <= b["start"] < b["end"] <= board["media"]["duration"]:
            raise ValueError("Invalid or overlapping range " + b["id"])
        last = b["end"]
    if not any(b["keep"] for b in board["beats"]):
        raise ValueError("Empty edit")


def apply_patch(board, patch):
    if (
        patch["sha256"] != board["sha256"]
        or patch["expectedRevision"] != board["revision"]
    ):
        raise ValueError("Stale beat edit or different original")
    by_id = {b["id"]: b for b in board["beats"]}
    for item in patch.get("changes", []):
        beat = by_id[item["id"]]
        if set(item) - {
            "id",
            "start",
            "end",
            "role",
            "direction",
            "keep",
            "replacement",
            "label",
        }:
            raise ValueError("Unknown beat property")
        if "replacement" in item:
            beat["offset"] = 0
        elif "start" in item and beat["replacement"]:
            beat["offset"] = max(
                0, beat.get("offset", 0) + item["start"] - beat["start"]
            )
        beat.update(item)
    for entry in patch.get("cast", []):
        if not any(
            b["role"] == entry["role"] or entry["role"] in b.get("actors", [])
            for b in board["beats"]
        ):
            raise ValueError("Unknown role " + entry["role"])
        board["cast"][entry["role"]] = entry["identity"]
    for correction in patch.get("words", []):
        if correction["index"] < 0:
            raise ValueError("Invalid word index")
        board["words"][correction["index"]].update(
            text=correction["text"], review=False
        )
    for cut in patch.get("skip", []):
        start, end = cut["start"], cut["end"]
        if not 0 <= start < end <= board["media"]["duration"]:
            raise ValueError("Skip outside source")
        edited = []
        for beat in board["beats"]:
            edges = (
                [beat["start"]]
                + [v for v in (start, end) if beat["start"] < v < beat["end"]]
                + [beat["end"]]
            )
            for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
                part = dict(beat, start=lo, end=hi)
                if i:
                    part["id"] = beat["id"] + "_" + str(round(lo * 1000))
                    if beat["replacement"]:
                        part["offset"] = beat.get("offset", 0) + lo - beat["start"]
                if start <= lo and hi <= end:
                    part["keep"] = False
                edited.append(part)
        board["beats"] = edited
    if "captions" in patch:
        board["captions"] = patch["captions"]
    board["revision"] += 1


def review_key(board, b, sha):
    roles = [b["role"], *b.get("actors", [])]
    return dict(
        sha256=sha,
        source=board["sha256"],
        beat=b["id"],
        take=b["replacement"],
        offset=b.get("offset", 0),
        start=b["start"],
        end=b["end"],
        direction=b["direction"],
        roles=roles,
        cast=[board["cast"].get(role, "") for role in roles],
    )


def requests(board):
    jobs = []
    for b in board["beats"]:
        roles = list(dict.fromkeys([b["role"], *b.get("actors", [])]))
        assigned = {
            role: board["cast"][role] for role in roles if board["cast"].get(role)
        }
        identity = board["cast"].get(b["role"], "")
        review = b.get("takeReview") or {}
        reviewed = (
            b["replacement"]
            and review.get("sha256")
            and review == review_key(board, b, review["sha256"])
        )
        if b["keep"] and not reviewed and (assigned or b["direction"]):
            jobs.append(
                dict(
                    beat=b["id"],
                    state="review_take" if b["replacement"] else "needs_take",
                    candidate=b["replacement"],
                    sourceSha256=board["sha256"],
                    start=b["start"],
                    end=b["end"],
                    duration=b["end"] - b["start"],
                    role=b["role"],
                    identity=identity,
                    cast=assigned,
                    direction=b["direction"],
                    audio="preserve original",
                    output=b["id"] + ".mp4",
                )
            )
    return jobs


def render(root, board, output):
    media = board["media"]
    if requests(board):
        print("Draft with pending cast or shot requests. Run requests to review them.")
    if board["captions"] and any(w.get("review") for w in board["words"]):
        print("Draft omits unconfirmed lyric cues. Review flagged words in Lyrics.")
    source = local(root, board["source"])
    w, h = (media[k] // 2 * 2 for k in ("width", "height"))
    spans = []
    clock = 0
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        tmp = Path(tmp)
        for b in board["beats"]:
            if not b["keep"]:
                continue
            duration = b["end"] - b["start"]
            alt = b["replacement"]
            clip = local(root, alt) if alt else source
            offset = b.get("offset", 0) if alt else b["start"]
            if not 0 <= offset < math.inf:
                raise ValueError("Invalid media offset")
            if alt and probe(clip)["duration"] + 0.04 < duration + offset:
                raise ValueError("Replacement too short for " + b["id"])
            part = tmp / f"{len(spans)}.mp4"
            vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
            frames = round((clock + duration) * 30) - round(clock * 30)
            if frames < 1:
                raise ValueError("Beat shorter than one output frame: " + b["id"])
            ffmpeg(
                "-ss",
                str(offset),
                "-i",
                clip,
                "-frames:v",
                str(frames),
                "-an",
                "-vf",
                vf + ",tpad=stop_mode=clone:stop_duration=0.1",
                "-pix_fmt",
                "yuv420p",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                part,
            )
            spans.append(
                dict(
                    id=b["id"],
                    sourceStart=b["start"],
                    start=clock,
                    duration=duration,
                    video=clip.name,
                    offset=offset,
                    sha256=digest(clip) if alt else board["sha256"],
                )
            )
            clock += duration
        (tmp / "parts.txt").write_text(
            "".join(f"file '{i}.mp4'\n" for i in range(len(spans)))
        )
        args = ["-f", "concat", "-safe", "1", "-i", tmp / "parts.txt"]
        contiguous = abs(clock - media["duration"]) < 0.00001
        if (
            contiguous
            and (media.get("audioCodec") or probe(source)["audioCodec"]) == "aac"
        ):
            args += ["-i", source, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "copy"]
        elif media["audio"]:
            ranges = []
            for s in spans:
                start = s["sourceStart"]
                if ranges and abs(ranges[-1][1] - start) < 0.00001:
                    ranges[-1][1] = start + s["duration"]
                else:
                    ranges.append([start, start + s["duration"]])
            trims = [
                f"[1:a:0]atrim=start={a}:end={z},asetpts=PTS-STARTPTS[a{i}]"
                for i, (a, z) in enumerate(ranges)
            ]
            join = (
                "".join(f"[a{i}]" for i in range(len(ranges)))
                + f"concat=n={len(ranges)}:v=0:a=1[a]"
            )
            args += [
                "-i",
                source,
                "-filter_complex",
                ";".join(trims + [join]),
                "-map",
                "0:v:0",
                "-map",
                "[a]",
                "-c:a",
                "aac",
            ]
        cues = []
        for s in spans:
            for word in board["words"]:
                lo = max(0, word["start"] - s["sourceStart"])
                hi = min(s["duration"], word["end"] - s["sourceStart"])
                if hi > lo and word["text"].strip() and not word.get("review"):
                    cues.append(
                        dict(
                            start=s["start"] + lo,
                            end=s["start"] + hi,
                            text=word["text"],
                        )
                    )
        if board["captions"] and cues:

            def stamp(t):
                ms = round(t * 1000)
                return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

            sub = tmp / "words.srt"
            sub.write_text(
                "".join(
                    f"{i + 1}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n\n"
                    for i, c in enumerate(cues)
                )
            )
            args += [
                "-vf",
                f"subtitles=filename='{sub}':force_style='Bold=1,Outline=2,MarginV=44'",
                "-c:v",
                "libx264",
            ]
        else:
            args += ["-c:v", "copy"]
        ffmpeg(*args, "-movflags", "+faststart", tmp / "final.mp4")
        (tmp / "final.mp4").replace(output)
        output.with_suffix(".timeline.json").write_text(
            json.dumps(
                dict(
                    board=board,
                    source=board["source"],
                    sha256=board["sha256"],
                    spans=spans,
                    words=cues,
                    captions=board["captions"],
                    media=media,
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    accept = sub.add_parser(
        "accept-take", help="Record a visually verified change against an exact take"
    )
    accept.add_argument("edit", type=Path)
    accept.add_argument("beat")
    accept.add_argument("sha256", help="Digest of the reviewed replacement")
    accept.add_argument("output", type=Path)
    build = sub.add_parser("inspect")
    build.add_argument("video", type=Path)
    build.add_argument("output", type=Path)
    build.add_argument("--review", type=Path)
    build.add_argument("--transcript", type=Path)
    build.add_argument("--threshold", type=float, default=0.16)
    for action in ("render", "reopen", "requests", "apply", "extract", "standalone"):
        command = sub.add_parser(action)
        command.add_argument("edit", type=Path)
        if action == "render":
            command.add_argument(
                "--final", action="store_true", help="Require reviewed takes and lyrics"
            )
        if action == "apply":
            command.add_argument("patch", type=Path)
        if action in ("render", "apply", "extract", "standalone"):
            command.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.action == "inspect":
        if not 0 < args.threshold < 1:
            parser.error("Choose a scene threshold between zero and one")
        destination = args.output.resolve()
        if destination.exists():
            parser.error("Choose a fresh output directory")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
            args.output = Path(tmp) / "board"
            analyze(args)
            args.output.rename(destination)
        print(destination / "index.html")
    else:
        board = json.loads(args.edit.read_text())
        root = args.edit.resolve().parent
        validate(root, board)
        if args.action == "accept-take":
            beat = next((b for b in board["beats"] if b["id"] == args.beat), None)
            if (
                not beat
                or not beat["replacement"]
                or args.output.resolve().parent != root
            ):
                parser.error("Attach the take first and save beside board.json")
            path = local(root, beat["replacement"])
            if digest(path) != args.sha256 or args.sha256 == board["sha256"]:
                parser.error(
                    "Expected the reviewed take digest, distinct from the original"
                )
            info = probe(path)
            if (
                info["duration"] + 1 / 30
                < beat.get("offset", 0) + beat["end"] - beat["start"]
            ):
                parser.error("Take does not cover the shot")
            beat["takeReview"] = review_key(board, beat, args.sha256)
            board["revision"] += 1
            with args.output.open("x") as out:
                json.dump(board, out, indent=2)
            publish(root, board)
            print(json.dumps(requests(board), indent=2))
        elif args.action == "apply":
            if args.output.resolve().parent != root:
                parser.error("Keep the new edit in the board directory")
            patch = json.loads(args.patch.read_text())
            apply_patch(board, patch.get("patch", patch))
            validate(root, board)
            with args.output.open("x") as out:
                json.dump(board, out, indent=2)
            publish(root, board)
            print(json.dumps(requests(board), indent=2))
        elif args.action == "standalone":
            output = html(root, board, True)
            with args.output.open("x") as f:
                f.write(output)
        elif args.action == "extract":
            jobs = requests(board)
            args.output.mkdir(parents=True, exist_ok=False)
            for job in jobs:
                ffmpeg(
                    "-ss",
                    str(job["start"]),
                    "-i",
                    local(root, board["source"]),
                    "-t",
                    str(job["duration"]),
                    "-an",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    args.output / ("source-" + job["output"]),
                )
            (args.output / "requests.json").write_text(json.dumps(jobs, indent=2))
        elif args.action == "requests":
            print(json.dumps(requests(board), indent=2))
        elif args.action == "reopen":
            publish(root, board)
        else:
            if (
                args.output.exists()
                or args.output.with_suffix(".timeline.json").exists()
            ):
                parser.error("Choose a fresh output filename")
            if args.final and requests(board):
                parser.error("Review outstanding shot changes before final render")
            if (
                args.final
                and board["captions"]
                and any(
                    w.get("review")
                    and any(
                        b["keep"] and b["start"] < w["end"] and b["end"] > w["start"]
                        for b in board["beats"]
                    )
                    for w in board["words"]
                )
            ):
                parser.error("Review flagged lyrics before final render")
            render(root, board, args.output.resolve())
