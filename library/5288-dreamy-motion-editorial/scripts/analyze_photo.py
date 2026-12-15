#!/usr/bin/env python3
"""Convert human-observed photo traits into a dreamy editorial art-direction brief."""

from __future__ import annotations

import argparse
import json
from typing import Iterable


MECHANISMS = (
    "crowd-drift",
    "floral-diffusion",
    "glass-memory",
    "backlit-halation",
    "low-angle-color-field",
    "passing-gesture",
)


class PhotoObservations:
    def __init__(
        self,
        subject="portrait",
        light="flat",
        motion="still",
        depth="shallow",
        reflection=False,
        flora=False,
        background="indoor",
        risks=None,
        strength="dream-haze",
        fidelity="semantic-core",
    ):
        self.subject = subject
        self.light = light
        self.motion = motion
        self.depth = depth
        self.reflection = bool(reflection)
        self.flora = bool(flora)
        self.background = background
        self.risks = list(risks or [])
        self.strength = strength
        self.fidelity = fidelity


def add(scores, mechanism, points, reason, reasons):
    scores[mechanism] += points
    if points > 0:
        reasons[mechanism].append(reason)


def preservation_constraints(observations):
    constraints = []
    risks = set(observations.risks)
    if "face" in risks:
        constraints.append("protect face identity")
    if "faces" in risks or observations.subject == "group":
        constraints.append("protect all recognizable faces")
    if observations.subject == "product" or {"geometry", "text"} & risks:
        constraints.append("protect product geometry and labels")
    if "hands" in risks:
        constraints.append("protect hand anatomy and finger count")
    if not constraints:
        constraints.append("preserve the source subject and composition anchor")
    constraints.append("apply blur mainly to secondary layers")
    constraints.append("do not invent unrelated props, flowers, clothing, or text")
    return constraints


def palette_direction(observations):
    if observations.light == "night":
        return "ink blue and deep cyan shadows with amber, coral, or neon warmth"
    if observations.flora or observations.subject == "flower":
        return "deep green or blue-black base with honey yellow, coral, and flower-pink highlights"
    if observations.light == "backlit":
        return "cool environmental shadows with honey-gold halation and natural warm skin"
    if observations.background == "indoor":
        return "muted charcoal, dusty cyan, and warm window-light cream"
    return "cobalt, ink green, and charcoal balanced by one restrained warm accent"

def composition_guidance(observations):
    if observations.fidelity == "identity-lock":
        negative_space_target = "30-50%"
        subject_scale = "35-55% of frame"
        max_context_cues = 3
        negative_space_mode = "kinetic-subtle"
        motion_coverage = "20-35%"
        quiet_space_target = "20-35%"
        retain_secondary_motion_forms = "1-2 large blurred forms"
    elif observations.fidelity == "experimental-abstraction" or observations.strength == "experimental-memory":
        negative_space_target = "60-80%"
        subject_scale = "15-30% of frame"
        max_context_cues = 1
        negative_space_mode = "kinetic"
        motion_coverage = "50-70%"
        quiet_space_target = "10-20%"
        retain_secondary_motion_forms = "3-5 large blurred forms"
    elif observations.strength == "restrained-premium":
        negative_space_target = "40-60%"
        subject_scale = "30-45% of frame"
        max_context_cues = 2
        negative_space_mode = "kinetic-subtle"
        motion_coverage = "25-40%"
        quiet_space_target = "20-35%"
        retain_secondary_motion_forms = "1-3 large blurred forms"
    else:
        negative_space_target = "45-70%"
        subject_scale = "25-40% of frame"
        max_context_cues = 2
        negative_space_mode = "kinetic"
        motion_coverage = "35-55%"
        quiet_space_target = "15-30%"
        retain_secondary_motion_forms = "2-4 large blurred forms"

    if observations.subject == "product":
        keep = ["hero product geometry", "one material or label cue", "one native accent color"]
    elif observations.subject == "group":
        keep = ["one hero relationship or gesture", "recognizable key faces", "one contextual color cue"]
    elif observations.subject == "flower":
        keep = ["one hero blossom or botanical silhouette", "one petal or stem cue", "one native accent color"]
    else:
        keep = ["hero identity and gesture", "one clothing or object cue", "one native accent color"]

    fade = [
        "background signage",
        "secondary architecture and street detail",
        "nonessential people, vehicles, furniture, and texture",
    ]
    remove = [
        "unnecessary secondary objects",
        "duplicate people or repeated props",
        "small high-contrast clutter outside the hero zone",
    ]
    return {
        "preservation_mode": observations.fidelity,
        "negative_space_target": negative_space_target,
        "subject_scale": subject_scale,
        "max_context_cues": max_context_cues,
        "negative_space_mode": negative_space_mode,
        "motion_coverage": motion_coverage,
        "quiet_space_target": quiet_space_target,
        "retain_secondary_motion_forms": retain_secondary_motion_forms,
        "dynamic_layers": [
            "near-lens directional motion veil",
            "midground secondary-form drag",
            "background light and color trails",
        ],
        "keep": keep,
        "fade": fade,
        "remove": remove,
        "background_treatment": "transform nonessential detail into broad directional motion veils, stretched translucent figures or objects, smeared light and color trails, with only a smaller quiet tonal field",
    }

def analyze_observations(observations):
    scores = {name: 0 for name in MECHANISMS}
    reasons = {name: [] for name in MECHANISMS}

    add(scores, "floral-diffusion", 8 if observations.flora else 0, "existing flora can become a believable foreground layer", reasons)
    add(scores, "floral-diffusion", 6 if observations.subject == "flower" else 0, "the subject already supports botanical diffusion", reasons)

    add(scores, "glass-memory", 8 if observations.reflection else 0, "a real reflective surface supports layered memory imagery", reasons)
    add(scores, "glass-memory", 2 if observations.light == "night" else 0, "night lights gain depth through controlled reflections", reasons)
    add(scores, "glass-memory", 1 if observations.background == "indoor" else 0, "windows or mirrors can add depth without changing the scene", reasons)

    add(scores, "crowd-drift", 7 if observations.subject == "group" else 0, "multiple people support selective motion separation", reasons)
    add(scores, "crowd-drift", 4 if observations.motion in {"walking", "crowd", "traffic"} else 0, "existing movement supports slow-shutter drag", reasons)
    add(scores, "crowd-drift", 2 if observations.background == "street" else 0, "street context makes passing motion plausible", reasons)
    if observations.subject == "product":
        scores["crowd-drift"] -= 8

    add(scores, "backlit-halation", 7 if observations.light == "backlit" else 0, "existing backlight can bloom without inventing a new source", reasons)
    add(scores, "backlit-halation", 2 if observations.light in {"hard-sun", "window"} else 0, "directional light supports highlight bloom", reasons)
    add(scores, "backlit-halation", 1 if observations.light == "flat" else 0, "a restrained directional glow can rescue flat light", reasons)

    add(scores, "low-angle-color-field", 5 if observations.background in {"sky", "open", "wall"} else 0, "a broad color field can create graphic negative space", reasons)
    add(scores, "low-angle-color-field", 2 if observations.subject in {"portrait", "product"} else 0, "a single subject can hold a low-angle composition", reasons)

    add(scores, "passing-gesture", 3 if observations.motion in {"turning", "reaching", "wind", "still"} else 0, "a nearby gesture can create motion without replacing the scene", reasons)
    add(scores, "passing-gesture", 2 if observations.background in {"indoor", "studio"} else 0, "foreground fabric, hair, paper, or light can add depth in a controlled space", reasons)
    add(scores, "passing-gesture", 1 if observations.subject in {"portrait", "product"} else 0, "the main subject can remain the sharp anchor", reasons)

    add(scores, "glass-memory", 1 if observations.depth == "layered" else 0, "layered depth supports optical overlap", reasons)
    add(scores, "passing-gesture", 1 if observations.depth == "shallow" else 0, "a soft foreground can create missing depth", reasons)

    ranked = sorted(MECHANISMS, key=lambda name: (-scores[name], MECHANISMS.index(name)))
    primary = ranked[0]
    support = ranked[1] if scores[ranked[1]] >= 3 and scores[ranked[1]] >= scores[primary] - 4 else None
    if support == primary:
        support = None

    rationale = "; ".join(reasons[primary][:2]) or "this route introduces controlled optical depth while preserving the source"
    return {
        "primary": primary,
        "support": support,
        "strength": observations.strength,
        "palette": palette_direction(observations),
        "rationale": rationale,
        "constraints": preservation_constraints(observations),
        "composition": composition_guidance(observations),
        "scores": scores,
    }


def comma_list(value: str) -> Iterable[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subject", default="portrait")
    parser.add_argument("--light", default="flat")
    parser.add_argument("--motion", default="still")
    parser.add_argument("--depth", default="shallow")
    parser.add_argument("--background", default="indoor")
    parser.add_argument("--reflection", action="store_true")
    parser.add_argument("--flora", action="store_true")
    parser.add_argument("--risks", default="face", help="Comma-separated: face,faces,hands,geometry,text")
    parser.add_argument("--strength", choices=("restrained-premium", "dream-haze", "experimental-memory"), default="dream-haze")
    parser.add_argument("--fidelity", choices=("semantic-core", "identity-lock", "experimental-abstraction"), default="semantic-core")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    result = analyze_observations(
        PhotoObservations(
            subject=args.subject,
            light=args.light,
            motion=args.motion,
            depth=args.depth,
            reflection=args.reflection,
            flora=args.flora,
            background=args.background,
            risks=comma_list(args.risks),
            strength=args.strength,
            fidelity=args.fidelity,
        )
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"primary: {result['primary']}")
        print(f"support: {result['support'] or 'none'}")
        print(f"strength: {result['strength']}")
        print(f"palette: {result['palette']}")
        print(f"rationale: {result['rationale']}")
        print(f"negative-space: {result['composition']['negative_space_target']}")
        print(f"subject-scale: {result['composition']['subject_scale']}")
        print("constraints:")
        for constraint in result["constraints"]:
            print(f"  - {constraint}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
