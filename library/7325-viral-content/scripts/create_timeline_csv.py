#!/usr/bin/env python3
"""Esporta la timeline di un creative blueprint in CSV."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

FIELDS = [
    "start",
    "end",
    "spoken_line",
    "on_screen_text",
    "visual_action",
    "audio_cue",
    "narrative_function",
    "retention_risk",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blueprint", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    try:
        data = json.loads(args.blueprint.read_text(encoding="utf-8"))
        timeline = data["timeline"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"Errore: {exc}", file=sys.stderr)
        return 2

    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for row in timeline:
            writer.writerow({field: row.get(field, "") for field in FIELDS})

    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
