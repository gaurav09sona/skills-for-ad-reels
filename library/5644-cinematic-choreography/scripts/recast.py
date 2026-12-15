"""Replace a role across staged shots and preserve its blocking, camera, and audio."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from board import digest, validate, publish, local

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("edit", type=Path)
parser.add_argument("review", type=Path)
parser.add_argument("role")
parser.add_argument("model", type=Path)
parser.add_argument("--license", required=True)
parser.add_argument("--origin", required=True)
parser.add_argument("--blender", default="blender")
args = parser.parse_args()
root = args.edit.resolve().parent
board = json.loads(args.edit.read_text())
validate(root, board)
review = json.loads(args.review.read_text())
if review["exportSha256"] != board["sha256"] or args.model.suffix.lower() != ".glb":
    raise ValueError("Expected the original scene manifest and a GLB model")
film = review["film"]
asset_root = args.review.resolve().parent
if board.get("castSource"):
    prior = local(root, board["castSource"])
    asset_root = prior
    scene_file = local(prior, "film.json")
    if digest(scene_file) != board["castDigest"]:
        raise ValueError("The previous cast source changed")
    film = json.loads(scene_file.read_text())
film["revision"] += 1
film.pop("soundtrack", None)  # The board carries the source audio independently.
model_hash = digest(args.model)
work = root / ("cast-" + model_hash[:12] + "-r" + str(board["revision"] + 1))
work.mkdir(exist_ok=True)
output = root / (work.name + ".json")
if output.exists():
    raise ValueError("Reopen the existing cast edit before making another change")
model = dict(
    file=model_hash + ".glb",
    sha256=model_hash,
    license=args.license,
    origin=args.origin,
)
shutil.copyfile(args.model, work / model["file"])
affected = []
for i, shot in enumerate(film["shots"]):
    for actor in shot["actors"]:
        if actor["id"] == args.role and shot["route"] == "staged":
            actor.update(kind="model", model=model)
            affected.append((i, shot))
        elif "model" in actor and shot["route"] == "staged":
            asset = actor["model"]
            path = local(asset_root, asset["file"])
            if digest(path) != asset["sha256"]:
                raise ValueError(
                    "Supply the original verified model assets beside the review"
                )
            shutil.copyfile(path, work / path.name)
if not affected:
    raise ValueError("No staged appearances of this role")
plan = work / "film.json"
plan.write_text(json.dumps(film, indent=2))
for i, shot in affected:
    start = review["entries"][i]["startFrame"] / film["fps"]
    matches = [b for b in board["beats"] if b.get("shot") == shot["id"] and b["keep"]]
    if not matches:
        continue
    for b in matches:
        if (
            b["start"] < start - 0.001
            or b["end"] > start + shot["frames"] / film["fps"] + 0.04
        ):
            raise ValueError(
                "Rebuild from the original shot boundaries before recasting"
            )
    subprocess.run(
        [
            sys.executable,
            str(Path(__file__).with_name("produce.py")),
            str(plan),
            str(work / "render"),
            "--blender",
            args.blender,
            "--look",
            review["treatment"],
            "--width",
            str(board["media"]["width"]),
            "--shot",
            shot["id"],
        ],
        check=True,
    )
    clip = work / "render" / "proof" / f"{i:03}" / "clip.mp4"
    name = digest(clip) + ".mp4"
    shutil.copyfile(clip, root / name)
    for b in matches:
        b.update(replacement=name, offset=max(0, b["start"] - start), role=args.role)
if not any(
    b.get("shot") in [s["id"] for _, s in affected] and b["keep"]
    for b in board["beats"]
):
    raise ValueError(
        "Inspect the film with --review and select at least one affected beat"
    )
board["castSource"] = work.name
board["castDigest"] = digest(plan)
board["revision"] += 1
board["cast"][args.role] = args.model.stem
validate(root, board)
with output.open("x") as f:
    json.dump(board, f, indent=2)
publish(root, board)
print(output)
