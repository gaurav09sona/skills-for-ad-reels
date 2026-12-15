# shot_batch.py — batch-generate all layers of all shots from a shots definition file,
# then SAM-cut and composite each shot. Resumable: existing layer files are skipped.
#
# Usage:
#   python shot_batch.py shots.json [--only shot_01,shot_03] [--no-composite] [--keep-going]
#
# shots.json format:
# {
#   "project_dir": "D:/path/to/video_project",     # layers go to <project_dir>/shots/<id>/
#   "width": 1664, "height": 928, "steps": 50,      # optional, these are the defaults
#   "lightning": true,                              # optional: pass --lightning to the layer
#                                                   # generator (8-step LoRA, ~110s/image)
#   "shots": [
#     {"id": "shot_01",
#      "layers": [
#        {"name": "background", "prompt": "kraft paper grid layout ..."},
#        {"name": "character",  "prompt": "young engineer soldering ...",
#         "isolated": true, "seed": 123456}
#      ]}
#   ]
# }
# "isolated" defaults to true for every layer except the one named "background".
#
# After generation each shot dir matches the handoff contract in
# references/scene-design.md (background.png, <element>.png, <element>_cut.png,
# shot_layout.json, composite.png, _check/).
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "comfy_qwen_layer.py")
COMP = os.path.join(HERE, "composite_shot.py")


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots_json")
    ap.add_argument("--only", default=None, help="comma-separated shot ids to process")
    ap.add_argument("--no-composite", action="store_true", help="generate only, skip SAM cutout + composite")
    ap.add_argument("--keep-going", action="store_true", help="continue after a failed layer/shot")
    args = ap.parse_args()

    spec = json.load(open(args.shots_json, encoding="utf-8"))
    project = spec["project_dir"]
    width = spec.get("width", 1664)
    height = spec.get("height", 928)
    steps = spec.get("steps", 50)
    lightning = spec.get("lightning", False)
    only = set(args.only.split(",")) if args.only else None

    failures = []
    for shot in spec["shots"]:
        sid = shot["id"]
        if only and sid not in only:
            continue
        shot_dir = os.path.join(project, "shots", sid)
        os.makedirs(shot_dir, exist_ok=True)
        print(f"\n=== {sid} ===", flush=True)

        for layer in shot["layers"]:
            name = layer["name"]
            out_png = os.path.join(shot_dir, name + ".png")
            if os.path.exists(out_png):
                print(f"skip {sid}/{name} (exists)")
                continue
            isolated = layer.get("isolated", name != "background")
            cmd = [sys.executable, GEN, "--prompt", layer["prompt"],
                   "--out-dir", shot_dir, "--out-name", name,
                   "--width", str(width), "--height", str(height),
                   "--steps", str(layer.get("steps", steps))]
            if isolated:
                cmd.append("--isolated")
            if lightning:
                cmd.append("--lightning")
            if "seed" in layer:
                cmd += ["--seed", str(layer["seed"])]
            rc = run(cmd)
            if rc != 0:
                failures.append(f"{sid}/{name}: generation failed (rc={rc})")
                if not args.keep_going:
                    raise SystemExit("aborted: " + failures[-1])
                break  # composite is pointless with a missing layer

        else:
            if not args.no_composite:
                rc = run([sys.executable, COMP, "--shot-dir", shot_dir])
                if rc != 0:
                    failures.append(f"{sid}: composite failed (rc={rc})")
                    if not args.keep_going:
                        raise SystemExit("aborted: " + failures[-1])

    print("\n=== batch done ===")
    if failures:
        print("FAILURES:")
        for f in failures:
            print(" -", f)
        raise SystemExit(1)
    print("all shots generated and composited.")


if __name__ == "__main__":
    main()
