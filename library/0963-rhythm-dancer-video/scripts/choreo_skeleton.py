"""Code choreography: a 2D skeleton dance driven by cues.json, rendered as a stick-figure video,
plus per-clip target-pose cards for image-to-video models that accept only ONE reference image.

usage: choreo_skeleton.py CUES_JSON CHOREO_JSON OUT_DIR [--clip 9.64]
Outputs:
  OUT_DIR/skeleton.mp4          stick figure dancing to the cues (preview / motion reference)
  OUT_DIR/poses.json            joint positions per frame (30fps), keyed moves per section
  OUT_DIR/pose_card_XX.png      end pose of clip XX, drawn on green (for side-by-side reference)

CHOREO_JSON maps section names to a list of move names that loop on the beat, e.g.
  {"INTRO":["sway","nod"],"GROOVE":["step_l","step_r"],"DROP":["arms_up","jump","spin"],"HALF":["pose_book"],
   "OUTRO":["arms_up","jump","pose_v"]}
Each move lasts one beat (spin/jump: 2 beats). Keyframes land exactly on beats from cues.json;
between beats joints ease (smoothstep), so motion is continuous but hits on the beat.
"""
import argparse, json, math, os, subprocess
import numpy as np
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("cues"); ap.add_argument("choreo"); ap.add_argument("out")
ap.add_argument("--clip", type=float, default=None, help="seconds per generated clip (default: length/4)")
ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
cues = json.load(open(a.cues)); choreo = json.load(open(a.choreo))
BEAT = cues["bar"] / 4; LEN = cues["length"]; CLIP = a.clip or LEN / 4

# joint angles (degrees) per pose; 0 = pointing down, + = outward for left (screen right), - = outward for right;
# elbow/knee values bend inward toward the body when they share the sign of the shoulder/hip. torso lean, head tilt, arms (shoulder, elbow), legs (hip, knee), hip shift x
BASE = dict(lean=0, head=0, lsh=12, lel=10, rsh=-12, rel=-10, lhip=4, lkn=0, rhip=-4, rkn=0, dx=0, dy=0, turn=0)
P = lambda **k: {**BASE, **k}
POSES = {
    "rest":     P(),
    "book":     P(lsh=40, lel=110, rsh=-40, rel=-115),                                    # hugging notebook
    "sway_l":   P(lean=-6, head=-8, lsh=40, lel=110, rsh=-40, rel=-115, dx=-14),
    "sway_r":   P(lean=6, head=8, lsh=40, lel=110, rsh=-40, rel=-115, dx=14),
    "nod":      P(head=14, lsh=40, lel=110, rsh=-40, rel=-115, dy=6, lkn=8, rkn=-8),
    "baton_up": P(lsh=40, lel=110, rsh=-150, rel=-20, lean=3),                            # pen raised
    "baton_dn": P(lsh=40, lel=110, rsh=-95, rel=-40, lean=-2, dy=6, lkn=10, rkn=-10),
    "step_l":   P(lsh=40, lel=110, rsh=-120, rel=-30, lhip=18, lkn=12, rhip=-2, dx=-30, lean=-5),
    "step_r":   P(lsh=40, lel=110, rsh=-120, rel=-30, rhip=-18, rkn=-12, lhip=2, dx=30, lean=5),
    "arms_up":  P(lsh=165, lel=10, rsh=-165, rel=-10, dy=-4),
    "arms_dn":  P(lsh=60, lel=20, rsh=-60, rel=-20, dy=10, lkn=18, rkn=-18),
    "jump":     P(lsh=150, lel=30, rsh=-150, rel=-30, lhip=20, lkn=40, rhip=-20, rkn=-40, dy=-60),
    "spin_a":   P(lsh=95, lel=10, rsh=-95, rel=-10, turn=180),
    "spin_b":   P(lsh=95, lel=10, rsh=-95, rel=-10, turn=360),
    "write":    P(head=18, lsh=35, lel=95, rsh=-30, rel=-120, lean=4),                    # writing in notebook
    "pose_v":   P(head=-8, lsh=40, lel=110, rsh=-140, rel=60, lhip=6, rhip=-14, rkn=-25, lean=-4),  # V sign
}
MOVES = {  # move name -> list of (pose, beats)
    "sway": [("sway_l", 1), ("sway_r", 1)], "nod": [("nod", 1), ("book", 1)],
    "baton": [("baton_up", 1), ("baton_dn", 1)], "step_l": [("step_l", 1)], "step_r": [("step_r", 1)],
    "arms_up": [("arms_up", 1), ("arms_dn", 1)], "jump": [("jump", 1), ("arms_dn", 1)],
    "spin": [("spin_a", 1), ("spin_b", 1)], "write": [("write", 2)], "pose_book": [("write", 1), ("book", 1)],
    "pose_v": [("pose_v", 4)],
}

# timeline of (time, pose) keys on beats
keys = [(0.0, "book")]
for sec in cues["sections"]:
    seq = choreo.get(sec["name"], ["sway"]); t = sec["start"]; i = 0
    while t < sec["end"] - 1e-6:
        for pose, beats in MOVES[seq[i % len(seq)]]:
            if t >= sec["end"] - 1e-6: break
            t += beats * BEAT; keys.append((min(t, sec["end"]), pose))
        i += 1
keys.sort(key=lambda k: k[0])


def pose_at(t):
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u)
            A, B = POSES[p0], POSES[p1]
            out = {k: A[k] + (B[k] - A[k]) * u for k in A}
            if p1 == "spin_a" and A["turn"] >= 360: out["turn"] = u * 180   # keep spinning forward
            return out
    return POSES[keys[-1][1]]


def joints(p, W=720, H=1280):
    """return dict of 2D points for a front-facing figure; 'turn' squashes x to fake a body rotation."""
    sx = math.cos(math.radians(p["turn"]))
    cx, hip_y = W / 2 + p["dx"], H * .56 + p["dy"]
    pt = lambda x, y: (cx + (x - cx) * sx, y)
    lean = math.radians(p["lean"])
    neck = (cx + math.sin(lean) * 300, hip_y - math.cos(lean) * 300)
    head = (neck[0] + math.sin(lean + math.radians(p["head"])) * 70, neck[1] - math.cos(lean + math.radians(p["head"])) * 70)
    J = {"hip": (cx, hip_y), "neck": neck, "head": head}
    for side, s in (("l", 1), ("r", -1)):
        sh = (neck[0] + s * 70, neck[1] + 20)
        a1 = math.radians(p[side + "sh"]) + lean; a2 = a1 - math.radians(p[side + "el"])
        el = (sh[0] + math.sin(a1) * 120, sh[1] + math.cos(a1) * 120)
        wr = (el[0] + math.sin(a2) * 110, el[1] + math.cos(a2) * 110)
        hp = (cx + s * 40, hip_y)
        b1 = math.radians(p[side + "hip"]); b2 = b1 + math.radians(p[side + "kn"])
        kn = (hp[0] + math.sin(b1) * 170, hp[1] + math.cos(b1) * 170)
        an = (kn[0] + math.sin(b2) * 170, kn[1] + math.cos(b2) * 170)
        J.update({side + "sh": sh, side + "el": el, side + "wr": wr, side + "hp": hp, side + "kn": kn, side + "an": an})
    return {k: pt(*v) for k, v in J.items()}


BONES = [("neck", "hip"), ("neck", "head"), ("lsh", "rsh"), ("lhp", "rhp"), ("lsh", "lel"), ("lel", "lwr"), ("rsh", "rel"),
         ("rel", "rwr"), ("lhp", "lkn"), ("lkn", "lan"), ("rhp", "rkn"), ("rkn", "ran")]
COL = {"l": (255, 160, 60), "r": (60, 200, 255), "c": (240, 240, 240)}


def draw(p, bg=(0, 0, 0), W=720, H=1280, label=None):
    im = np.full((H, W, 3), bg, np.uint8); J = joints(p, W, H)
    for a_, b_ in BONES:
        side = a_[0] if a_[0] in "lr" and b_[0] == a_[0] else "c"
        cv2.line(im, tuple(map(int, J[a_])), tuple(map(int, J[b_])), COL[side], 14, cv2.LINE_AA)
    cv2.circle(im, tuple(map(int, J["head"])), 46, COL["c"], 10, cv2.LINE_AA)
    for k, v in J.items():
        cv2.circle(im, tuple(map(int, v)), 9, (255, 255, 255), -1, cv2.LINE_AA)
    if label:
        cv2.putText(im, label, (24, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 255, 255), 3, cv2.LINE_AA)
    return im


N = int(round(LEN * a.fps)); frames = []
vw = cv2.VideoWriter(os.path.join(a.out, "_sk.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), a.fps, (720, 1280))
beats_set = [round(h["t"] * a.fps) for h in cues["hits"] if h["type"] in ("kick", "snare", "clap")]
for f in range(N):
    t = f / a.fps; p = pose_at(t); frames.append({k: round(v, 2) for k, v in p.items()})
    sec = next(s["name"] for s in cues["sections"] if s["start"] <= t < s["end"] + 1e-6)
    im = draw(p, label=f"{sec}  {t:5.2f}s")
    if f in beats_set: cv2.circle(im, (680, 40), 18, (80, 220, 255), -1)
    vw.write(im)
vw.release()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(a.out, "_sk.mp4"), "-i", os.path.join(os.path.dirname(a.cues), "music.wav"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", os.path.join(a.out, "skeleton.mp4")], check=True)
os.remove(os.path.join(a.out, "_sk.mp4"))

# clip plan: for each clip, describe the moves inside it and draw its end pose on green
plan = []
n_clips = math.ceil(LEN / CLIP - 1e-6)
for c in range(n_clips):
    t0, t1 = c * CLIP, min(LEN, (c + 1) * CLIP)
    secs = [s["name"] for s in cues["sections"] if s["end"] > t0 and s["start"] < t1]
    moves = []
    for s in cues["sections"]:
        if s["end"] > t0 and s["start"] < t1:
            moves += choreo.get(s["name"], [])
    card = draw(pose_at(t1 - 1e-3), bg=(0, 255, 0))
    path = os.path.join(a.out, f"pose_card_{c + 1:02d}.png"); cv2.imwrite(path, card)
    plan.append({"clip": c + 1, "start": round(t0, 3), "end": round(t1, 3), "sections": secs,
                 "moves": list(dict.fromkeys(moves)), "end_pose_card": path,
                 "accents_in_clip": [round(x - t0, 2) for x in cues["accents"] if t0 <= x < t1]})
json.dump({"fps": a.fps, "beat": BEAT, "keys": keys, "frames": frames, "clips": plan},
          open(os.path.join(a.out, "poses.json"), "w"))
for p_ in plan:
    print(f"clip {p_['clip']}: {p_['start']:.2f}-{p_['end']:.2f}s {p_['sections']} moves={p_['moves']}")
print("wrote skeleton.mp4, poses.json, pose cards")
