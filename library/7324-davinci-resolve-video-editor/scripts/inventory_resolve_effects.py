from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path


DEFAULT_ARCHIVE = Path(r"C:\Program Files\Blackmagic Design\DaVinci Resolve\Fusion\Templates\Templates.drfx")
DEFAULT_AUDIO_DLLS = [
    Path(r"C:\Program Files\Blackmagic Design\DaVinci Resolve\BMDAudioPlugins.dll"),
    Path(r"C:\Program Files\Blackmagic Design\DaVinci Resolve\FairlightPage.dll"),
]

KNOWN_AUDIO_MODULES = {
    "AI_Dialog": "AI Dialogue",
    "AI_DialogAdvanced": "AI Dialogue Advanced",
    "AI_DialogRider": "AI Dialogue Rider",
    "AI_VoiceOverRecording": "AI Voice-Over Recording",
    "BMDAudioPitchShift": "Pitch Shift",
    "BMDChorus": "Chorus",
    "BMDConvolutionReverb": "Convolution Reverb",
    "BMDDeesser": "De-Esser",
    "BMDDialogProcessor": "Dialogue Processor",
    "BMDDistortion": "Distortion",
    "BMDEq": "Equalizer",
    "BMDFlanger": "Flanger",
    "BMDFrequency": "Frequency Analyzer",
    "BMDLimiter": "Limiter",
    "BMDMultiBandCompressor": "Multiband Compressor",
    "BMDNoiseReduction": "Noise Reduction",
    "BMDReverb": "Reverb",
    "BMDStereoDelay": "Stereo Delay",
    "BMDStereoEcho": "Stereo Echo",
    "BMDStereoFixer": "Stereo Fixer",
    "BMDStereoWidth": "Stereo Width",
    "BMDVoiceIsolationControl": "Voice Isolation",
}


def read_archive_entries(archive: Path) -> list[str]:
    proc = subprocess.run(
        ["tar", "-tf", str(archive)],
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def inventory_templates(entries: list[str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for entry in entries:
        if not entry.endswith(".setting"):
            continue
        parts = entry.split("/")
        if len(parts) < 3:
            continue
        group = f"{parts[0]}/{parts[1]}"
        groups[group].append(Path(entry).stem)
    for group in groups:
        groups[group] = sorted(set(groups[group]), key=str.lower)
    return dict(sorted(groups.items(), key=lambda item: (-len(item[1]), item[0].lower())))


def printable_strings(path: Path) -> set[str]:
    data = path.read_bytes()
    return {s.decode("latin1", "ignore") for s in re.findall(rb"[ -~]{4,}", data)}


def audio_inventory(dlls: list[Path]) -> dict[str, object]:
    strings: set[str] = set()
    scanned = [path for path in dlls if path.exists()]
    for path in scanned:
        strings |= printable_strings(path)

    modules = []
    for token, label in KNOWN_AUDIO_MODULES.items():
        if any(token in s for s in strings):
            modules.append({"token": token, "name": label})
    modules = sorted(modules, key=lambda item: item["name"].lower())

    ui_labels = sorted(
        {
            label
            for label in [
                "AI Dialogue Leveler",
                "AI Dialogue Separator",
                "AI Voice Isolation",
                "Chorus",
                "Compressor",
                "Delay",
                "Dialogue",
                "Dialogue Leveler",
                "Dialogue Matcher",
                "Dialogue Processor",
                "Dialogue Separator",
                "Distortion",
                "Equalizer",
                "Fairlight EQ",
                "Flanger",
                "Frequency",
                "Gate",
                "Limiter",
                "Multiband Compressor",
                "Noise Reduction",
                "Pitch",
                "Reverb",
                "Stereo Fixer",
                "Stereo Width",
                "Voice Convert",
                "Voice Isolation",
                "Voice-over",
            ]
            if label in strings
        }
    )

    resource_paths = sorted(
        {s for s in strings if s.startswith(":/Audio/") or s.startswith(":/Edit/Timeline/TrackElements/Transient")}
    )
    resource_groups: dict[str, list[str]] = defaultdict(list)
    for path in resource_paths:
        if path.startswith(":/Audio/Common/"):
            resource_groups[":/Audio/Common/"].append(path.rsplit("/", 1)[-1])
        elif path.startswith(":/Audio/Equalizer/"):
            resource_groups[":/Audio/Equalizer/"].append(path.rsplit("/", 1)[-1])
        elif path.startswith(":/Audio/Timeline/Clips/"):
            resource_groups[":/Audio/Timeline/Clips/"].append(path.rsplit("/", 1)[-1])
        elif path.startswith(":/Edit/Timeline/TrackElements/Transient"):
            resource_groups[":/Edit/Timeline/TrackElements/Transient"].append(path.rsplit("/", 1)[-1])
        else:
            resource_groups["other"].append(path)
    for key in list(resource_groups):
        resource_groups[key] = sorted(set(resource_groups[key]), key=str.lower)

    action_strings = sorted(
        {
            s
            for s in strings
            if any(
                needle in s
                for needle in [
                    "Apply Dialogue Profile",
                    "Apply Reverb Profile",
                    "Apply to Clip EQ",
                    "Apply to Track EQ",
                    "Capture Dialogue Profile",
                    "Capture Reverb Profile",
                    "Jump To Transient",
                    "OpenEQDialogForSelectedClips",
                    "Paste EQ to Clips",
                    "Reset EQ for Clips",
                    "Transient Detection",
                    "Voice Convert",
                    "Voice Isolation",
                    "Voice Isolation Native Multi-Channel",
                ]
            )
        }
    )

    return {
        "dlls_scanned": [str(path) for path in scanned],
        "modules": modules,
        "ui_labels": ui_labels,
        "resource_paths": resource_paths,
        "resource_groups": dict(sorted(resource_groups.items(), key=lambda item: (-len(item[1]), item[0].lower()))),
        "action_strings": action_strings,
    }


def build_markdown(video_groups: dict[str, list[str]], audio: dict[str, object]) -> str:
    lines: list[str] = []
    lines.append("# Resolve Effects Inventory")
    lines.append("")
    lines.append("## Visual Families")
    lines.append("")
    for group, names in video_groups.items():
        lines.append(f"- {group}: {len(names)}")
    lines.append("")
    for group in ["Edit/Effects", "Edit/Transitions"]:
        lines.append(f"## {group}")
        lines.append("")
        for name in video_groups.get(group, []):
            lines.append(f"- {name}")
        lines.append("")
    lines.append("## Fairlight Audio")
    lines.append("")
    lines.append("### Detected Modules")
    lines.append("")
    for item in audio["modules"]:
        lines.append(f"- {item['name']} (`{item['token']}`)")
    lines.append("")
    if audio["ui_labels"]:
        lines.append("### UI Labels")
        lines.append("")
        for label in audio["ui_labels"]:
            lines.append(f"- {label}")
        lines.append("")
    if audio["resource_groups"]:
        lines.append("### Resource Groups")
        lines.append("")
        for prefix, names in audio["resource_groups"].items():
            if prefix == "other":
                continue
            lines.append(f"- {prefix} ({len(names)})")
            sample = names[:10]
            if sample:
                lines.append(f"  - sample: {', '.join(sample)}")
        lines.append("")
    if audio["action_strings"]:
        lines.append("### Action Strings")
        lines.append("")
        for s in audio["action_strings"]:
            lines.append(f"- {s}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory Resolve effects, transitions, and Fairlight modules.")
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output-json", type=Path, default=Path("effects-inventory.json"))
    parser.add_argument("--output-md", type=Path, default=Path("effects-inventory.md"))
    args = parser.parse_args()

    if not args.archive.exists():
        raise FileNotFoundError(f"Missing archive: {args.archive}")

    entries = read_archive_entries(args.archive)
    video_groups = inventory_templates(entries)
    audio = audio_inventory(DEFAULT_AUDIO_DLLS)

    payload = {
        "archive": str(args.archive),
        "video_groups": video_groups,
        "audio": audio,
    }
    args.output_json.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")
    args.output_md.write_text(build_markdown(video_groups, audio), encoding="utf-8")

    print(f"Wrote {args.output_json}")
    print(f"Wrote {args.output_md}")
    print(f"Video groups: {len(video_groups)}")
    print(f"Audio modules: {len(audio['modules'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
