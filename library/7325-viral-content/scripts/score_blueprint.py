#!/usr/bin/env python3
"""Calcola il Viral Readiness Score di un creative blueprint.

Il punteggio è una rubrica di qualità del blueprint, non una previsione di views.
Usa solo la standard library.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

WEIGHTS = {
    "audience_relevance": 12,
    "hook_clarity": 12,
    "promise_payoff_alignment": 12,
    "retention_architecture": 14,
    "audio_motion_congruence": 10,
    "density": 8,
    "social_transmission": 10,
    "originality": 8,
    "platform_fit": 6,
    "accessibility": 4,
    "testability": 4,
}

PENALTIES = {
    "promise_mismatch": 20,
    "unverified_fact": 15,
    "rights_risk": 15,
    "premature_cta": 5,
    "multi_variable_test": 5,
    "superficial_copy": 10,
}


def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"File non trovato: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON non valido in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Il blueprint deve essere un oggetto JSON.")
    return data


def calculate_score(blueprint: dict[str, Any]) -> dict[str, Any]:
    inputs = blueprint.get("score_inputs")
    if not isinstance(inputs, dict):
        raise ValueError("Manca score_inputs.")

    missing = [key for key in WEIGHTS if key not in inputs]
    if missing:
        raise ValueError(f"Score inputs mancanti: {', '.join(missing)}")

    components: dict[str, float] = {}
    raw_score = 0.0
    for key, weight in WEIGHTS.items():
        value = inputs[key]
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{key} deve essere numerico.")
        if not 0 <= float(value) <= 1:
            raise ValueError(f"{key} deve essere compreso tra 0 e 1.")
        points = float(value) * weight
        components[key] = round(points, 2)
        raw_score += points

    penalty_flags = blueprint.get("penalties") or {}
    if not isinstance(penalty_flags, dict):
        raise ValueError("penalties deve essere un oggetto.")

    applied_penalties: dict[str, int] = {}
    total_penalty = 0
    for key, penalty in PENALTIES.items():
        if penalty_flags.get(key) is True:
            applied_penalties[key] = penalty
            total_penalty += penalty

    blocked = penalty_flags.get("blocked") is True
    final_score = max(0.0, min(100.0, raw_score - total_penalty))

    if blocked:
        band = "blocked"
        publishable = False
    elif final_score >= 85:
        band = "strong"
        publishable = True
    elif final_score >= 70:
        band = "promising"
        publishable = True
    elif final_score >= 55:
        band = "fragile"
        publishable = False
    else:
        band = "redesign"
        publishable = False

    ranked_components = sorted(
        components.items(), key=lambda item: item[1] / WEIGHTS[item[0]], reverse=True
    )
    strengths = [name for name, _ in ranked_components[:3]]
    risks = [name for name, _ in ranked_components[-3:]]

    return {
        "score": round(final_score, 1),
        "raw_score": round(raw_score, 1),
        "penalty_total": total_penalty,
        "applied_penalties": applied_penalties,
        "blocked": blocked,
        "publishable_by_score": publishable,
        "band": band,
        "components": components,
        "top_dimensions": strengths,
        "weakest_dimensions": risks,
        "disclaimer": "Il punteggio non garantisce viralità.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blueprint", type=Path, help="Percorso del creative blueprint JSON")
    parser.add_argument("--compact", action="store_true", help="Stampa JSON su una riga")
    args = parser.parse_args()

    try:
        result = calculate_score(load_json(args.blueprint))
    except ValueError as exc:
        print(f"Errore: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, ensure_ascii=False, indent=None if args.compact else 2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
