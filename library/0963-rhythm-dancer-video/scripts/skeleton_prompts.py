"""Turn the code skeleton (poses.json from choreo_skeleton.py) into per-clip, beat-timed motion prompts.

usage: skeleton_prompts.py POSES_JSON OUT_JSON
Writes a list of {"clip", "start", "end", "prompt"} where prompt is a second-by-second
choreography script (e.g. "0.0-0.5s: sway left; 0.5-1.1s: sway right; ..."), so a text+first-frame
video model follows the code's timing even though it cannot take a video reference.
"""
import json, sys

DESC = {
    "book": "hugs the notebook to her chest", "sway_l": "sways her body to the left", "sway_r": "sways to the right",
    "nod": "nods her head with a small knee bounce", "baton_up": "raises the pen high like a conductor's baton",
    "baton_dn": "brings the pen down on the beat with a small knee dip", "step_l": "takes a quick step to the left, pen arm out",
    "step_r": "takes a quick step to the right, pen arm out", "arms_up": "throws both arms straight up overhead",
    "arms_dn": "drops both arms down with a bounce", "jump": "does a small happy jump with arms up",
    "spin_a": "spins half a turn with arms out, dress and whale tail flaring", "spin_b": "completes the spin back to face the camera",
    "write": "looks down and writes a note in her notebook", "pose_v": "finishes with a cute V sign next to her eye, tilting her head",
}
poses = json.load(open(sys.argv[1]))
keys = poses["keys"]
out = []
for c in poses["clips"]:
    t0, t1 = c["start"], c["end"]
    steps, prev_t = [], t0
    for t, p in keys:
        if t <= t0 or t > t1 + 1e-6:
            continue
        steps.append((prev_t - t0, t - t0, p)); prev_t = t
    # merge identical consecutive poses
    merged = []
    for a, b, p in steps:
        if merged and merged[-1][2] == p:
            merged[-1] = (merged[-1][0], b, p)
        else:
            merged.append((a, b, p))
    script = "; ".join(f"{a:.1f}-{b:.1f}s {DESC.get(p, p)}" for a, b, p in merged)
    out.append({"clip": c["clip"], "start": t0, "end": t1, "sections": c["sections"], "script": script,
                "end_pose_card": c["end_pose_card"]})
json.dump(out, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
for o in out:
    print(f"clip {o['clip']} ({o['end'] - o['start']:.2f}s, {'/'.join(o['sections'])}): {o['script'][:220]}...")
