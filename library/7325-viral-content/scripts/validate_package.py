#!/usr/bin/env python3
"""Valida struttura e file JSON del pacchetto skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "manifest.json",
    "config/defaults.yaml",
    "config/agent_registry.json",
    "references/viral_mechanics.md",
    "references/audio_video_pattern_library.md",
    "references/platform_profiles.md",
    "references/metrics_and_experiments.md",
    "references/ethics_and_safety.md",
    "references/tools_contract.md",
    "references/sources.md",
    "schemas/content_brief.schema.json",
    "schemas/creative_blueprint.schema.json",
    "schemas/shot_plan.schema.json",
    "schemas/experiment_plan.schema.json",
    "schemas/performance_report.schema.json",
    "schemas/campaign_state.schema.json",
    "schemas/production_packet.schema.json",
    "scripts/score_blueprint.py",
]


def validate_json(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"JSON non valido {path.relative_to(ROOT)}: {exc}"]
    if path.name.endswith("schema.json") and "$schema" not in data:
        errors.append(f"Schema senza $schema: {path.relative_to(ROOT)}")
    return errors


def main() -> int:
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        path = ROOT / relative
        if not path.is_file():
            errors.append(f"File richiesto mancante: {relative}")

    for path in ROOT.rglob("*.json"):
        errors.extend(validate_json(path))

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8") if (ROOT / "SKILL.md").exists() else ""
    if not skill_text.startswith("---\n"):
        errors.append("SKILL.md non contiene frontmatter YAML iniziale.")
    if "non garantisce" not in skill_text.lower() and "non promette" not in skill_text.lower():
        errors.append("SKILL.md deve includere il limite sulla garanzia di viralità.")

    prompt_count = len(list((ROOT / "prompts").glob("*.md")))
    if prompt_count < 10:
        errors.append(f"Prompt specialistici insufficienti: {prompt_count}")

    if errors:
        print("VALIDAZIONE FALLITA")
        for error in errors:
            print(f"- {error}")
        return 1

    print("VALIDAZIONE OK")
    print(f"Root: {ROOT}")
    print(f"Prompt: {prompt_count}")
    print(f"Schema JSON: {len(list((ROOT / 'schemas').glob('*.json')))}")
    print(f"File totali: {len([p for p in ROOT.rglob('*') if p.is_file()])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
