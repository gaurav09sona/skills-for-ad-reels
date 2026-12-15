"""Create a self-contained topic folder and data-driven video manifest."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SCENE_DURATIONS = (2.3, 2.3, 2.0, 5.0, 5.0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument(
        "--pair",
        action="append",
        required=True,
        help='Comparison pair in "Left|Right" form. Repeat once for a second pair.',
    )
    parser.add_argument("--video-id", help="Optional kebab-case output ID")
    parser.add_argument("--voice", default="af_bella")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def parse_pairs(values: list[str]) -> list[tuple[str, str]]:
    if len(values) not in {1, 2}:
        raise ValueError("Provide one or two --pair values.")
    pairs: list[tuple[str, str]] = []
    for value in values:
        parts = [part.strip() for part in value.split("|", maxsplit=1)]
        if len(parts) != 2 or not all(parts):
            raise ValueError(f'Invalid pair {value!r}; expected "Left|Right".')
        pairs.append((parts[0], parts[1]))
    return pairs


def write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"Refusing to replace existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def write_json(path: Path, value: object, force: bool) -> None:
    write_text(path, json.dumps(value, indent=2, ensure_ascii=False), force)


def main() -> None:
    args = parse_args()
    pairs = parse_pairs(args.pair)
    generated_id = "-".join(
        f"{slugify(left)}-vs-{slugify(right)}" for left, right in pairs
    )
    video_id = args.video_id or generated_id
    if slugify(video_id) != video_id:
        raise ValueError("--video-id must be lowercase kebab-case.")

    project = args.project.resolve()
    topic = project / "public" / "videos" / video_id
    for relative in (
        "assets/reference",
        "assets/presenter",
        "audio",
        "images",
        "output",
        "sources",
    ):
        (topic / relative).mkdir(parents=True, exist_ok=True)

    scenes: list[dict[str, object]] = []
    content_scenes: list[dict[str, object]] = []
    narration: list[str] = []
    scene_number = 1

    for left, right in pairs:
        lines = [
            f"This is {left}.",
            f"This is {right}.",
            "What's the difference?",
            f"[Replace with a short, accurate explanation of {left}.]",
            f"[Replace with a short explanation of {right} that contrasts it with {left}.]",
        ]
        story = [
            (
                left.upper(),
                f"THIS IS {left.upper()}",
                f"Large {left} example in the upper half; consistent stickman presenter below pointing up-left",
            ),
            (
                right.upper(),
                f"THIS IS {right.upper()}",
                f"Large {right} example in the upper half; same stickman presenter below pointing up-right",
            ),
            (
                "WHAT'S THE DIFFERENCE?",
                "",
                f"{left} and {right} examples side by side above a questioning stickman presenter with open palms and question marks",
            ),
            (
                left.upper(),
                "",
                f"{left} example with one short definition; same stickman presenter in a teaching pose",
            ),
            (
                right.upper(),
                "",
                f"{right} example with one direct contrast to {left}; same stickman presenter in a teaching pose",
            ),
        ]
        narration.extend(lines)
        for offset, (headline, caption, visual) in enumerate(story):
            filename = f"scene-{scene_number:02d}.png"
            scenes.append(
                {
                    "id": f"scene-{scene_number:02d}",
                    "image": f"videos/{video_id}/images/{filename}",
                    "durationInSeconds": SCENE_DURATIONS[offset],
                    "fit": "cover",
                    "transition": {"type": "cut"},
                }
            )
            content_scenes.append(
                {
                    "number": scene_number,
                    "headline": headline,
                    "caption": caption,
                    "visual": visual,
                    "narration": lines[offset],
                }
            )
            scene_number += 1

    title = " and ".join(f"{left} vs. {right}" for left, right in pairs)
    content = {
        "topic": title,
        "format": "YouTube Short",
        "visualStyle": {
            "format": "viral stick-figure comparison meme",
            "canvas": "clean white 9:16 background with bold black uppercase typography",
            "presenter": "one consistent expressive stickman character with white sneakers; match requested gender and default to female-presenting with the default female voice",
            "continuity": "preserve face, proportions, line weight, hands, and footwear in every scene",
        },
        "voice": {
            "engine": "Kokoro",
            "voice": args.voice,
            "language": "American English",
            "speed": 1.08,
            "direction": "Alive, clear, energetic, and educational",
        },
        "scenes": content_scenes,
    }
    manifest = {
        "id": video_id,
        "title": title,
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "audio": {
            "src": f"videos/{video_id}/audio/voiceover.wav",
            "startAtSeconds": 0,
            "volume": 1,
            "playbackRate": 1,
            "optional": True,
        },
        "captionsEnabled": False,
        "captions": [],
        "scenes": scenes,
    }

    write_json(topic / "content.json", content, args.force)
    write_json(topic / "video.json", manifest, args.force)
    write_text(topic / "narration.txt", "\n".join(narration), args.force)
    write_text(
        topic / "sources" / "SOURCES.md",
        f"# Sources for {title}\n\nAdd definition and asset sources before production.",
        args.force,
    )
    write_text(
        topic / "publishing.md",
        (
            "# Publishing copy\n\n## Title\n\n"
            f"{title}: What's the Difference?\n\n"
            "## Description\n\n[Write a short accurate description.]\n\n"
            "## Hashtags\n\n#WhatsTheDifference #LearnSomething #Shorts"
        ),
        args.force,
    )
    print(f"Created topic package: {topic}")
    print("Replace narration placeholders and add complete scene images before voice generation.")
    print("Then run: python scripts/sync_registry.py --project .")


if __name__ == "__main__":
    main()
