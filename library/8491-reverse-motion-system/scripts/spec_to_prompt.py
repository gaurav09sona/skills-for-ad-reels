#!/usr/bin/env python3
"""
spec_to_prompt.py — The Reverse Motion System, stage 2/2.

Converts a measured spec.json into a structured JSON video prompt where
every camera move, shape and colour is a measured value — you are not
prompting blind. The output is built for conversational video models
(Google Omni JSON prompting) and ships through the Higgsfield MCP.

Usage:
    python spec_to_prompt.py spec.json [-o prompt.json] [--style "neon motion graphics"]

Then render (inside Claude Code, Higgsfield MCP connected):
    "Generate this video on Higgsfield from prompt.json — pick the Google
     Omni model if available, otherwise Seedance 2.0, 9:16, 1080p."
"""

import argparse
import json


CAMERA_PHRASES = {
    "push-in":  "slow push in toward the subject",
    "pull-back": "steady pull back revealing the frame",
    "roll-cw":  "clockwise roll",
    "roll-ccw": "counter-clockwise roll",
    "pan":      "lateral pan",
    "tilt":     "vertical tilt",
    "static":   "locked-off static camera",
    "none":     "hold",
}

SHAPE_PHRASES = {"square": "a square outline", "rect": "a rectangular block",
                 "line": "a thin line element"}


def zone(cx, cy):
    h = "left" if cx < 0.38 else ("right" if cx > 0.62 else "center")
    v = "top" if cy < 0.38 else ("bottom" if cy > 0.62 else "middle")
    return f"{v}-{h}" if (h, v) != ("center", "middle") else "center frame"


def describe_beat(beat, style):
    els = beat.get("elements", [])
    pal = beat.get("palette", [])
    cam = beat.get("camera", {})
    parts = []
    if els:
        main = els[0]
        parts.append(f"{SHAPE_PHRASES.get(main['shape'], 'a graphic element')} "
                     f"at {zone(*main['center_norm'])}, "
                     f"covering {round(main['size_norm'][0] * 100)}% of frame width")
        if len(els) > 1:
            parts.append(f"{len(els) - 1} secondary elements arranged around it")
    else:
        parts.append(f"minimal {style} composition")
    if pal:
        parts.append("palette locked to " + ", ".join(pal[:3]))
    move = cam.get("move", "static")
    speed = ""
    if cam.get("scale_per_frame"):
        s = cam["scale_per_frame"]
        speed = " (fast)" if abs(s - 1) > 0.02 else " (subtle)"
    parts.append(f"camera: {CAMERA_PHRASES.get(move, move)}{speed}")
    return ". ".join(p[0].upper() + p[1:] for p in parts) + "."


def convert(spec, style):
    fps = spec["source"]["fps"]
    shots, transition_in = [], "hard cut"
    for beat in spec["beats"]:
        dur = round(beat["time"][1] - beat["time"][0], 2)
        if beat["kind"] == "black-gap":
            transition_in = "dissolve through black"
            continue
        if beat["kind"] == "flash":
            transition_in = "hard white flash, two frames"
            continue
        shots.append({
            "duration_s": dur,
            "transition_in": transition_in,
            "description": describe_beat(beat, style),
            "camera": beat.get("camera", {}),
            "palette": beat.get("palette", []),
        })
        transition_in = "hard cut"
    return {
        "format": {"aspect_ratio": "9:16", "fps": fps,
                   "duration_s": spec["source"]["duration_s"]},
        "style": {
            "base": style,
            "look": spec.get("look", {}),
            "rule": "every value in this prompt is measured from a reference, "
                    "follow it exactly instead of improvising",
        },
        "shots": shots,
    }


def main():
    ap = argparse.ArgumentParser(description="spec.json -> structured video prompt")
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", default="prompt.json")
    ap.add_argument("--style", default="neon motion graphics on black")
    args = ap.parse_args()

    with open(args.spec) as f:
        spec = json.load(f)
    prompt = convert(spec, args.style)
    with open(args.out, "w") as f:
        json.dump(prompt, f, indent=2)
    print(f"prompt written -> {args.out}  ({len(prompt['shots'])} shots, "
          f"{prompt['format']['duration_s']}s total)")
    print("\nNext: render it through the Higgsfield MCP inside Claude Code:")
    print('  "Generate this video from prompt.json — Google Omni model if')
    print('   available, otherwise Seedance 2.0. 9:16, 1080p."')


if __name__ == "__main__":
    main()
