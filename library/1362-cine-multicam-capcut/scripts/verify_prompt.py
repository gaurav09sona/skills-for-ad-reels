#!/usr/bin/env python3
"""Verify a delivered cine-multicam-capcut prompt's structural invariants.

The shot design varies per video, so this verifier checks STRUCTURE, not bytes.

Usage: python verify_prompt.py <delivered_prompt.txt> --duration <seconds>

PASS iff:
  - required sections appear in order: CRITICAL, CAMERA SEQUENCE,
    CAMERA RHYTHM, REAL CAMERA IMPERFECTIONS, CONTINUITY, FINAL FEEL;
  - CRITICAL opens by declaring the video's exact duration TWICE
    (declaration + reinforcement echo), and both numbers equal --duration;
  - the template's load-bearing sentences are present (performance lock,
    simultaneous-cameras framing, chronological-moment line, hard-cuts rule,
    the full negatives list);
  - 4-8 shot blocks with `MM:SS.d–MM:SS.d — NAME` headers: ascending, chained
    (end N == start N+1), first at 00:00, last == --duration (within 0.1s).
    The whole take travels as ONE prompt — there is NO part cap here, and
    segmentation is out of scope by design;
  - the shot count declared in CAMERA RHYTHM ("Use N distinct shots") and in
    CONTINUITY ("Imagine N real cameras") matches the blocks actually written;
  - shot durations are not all equal (uneven-rhythm rule);
  - at most ONE dynamic-surprise shot (marked "noticeably dynamic");
  - no tokens from other multi-camera formats (static-angle cuts, camera whips,
    on-screen supers) — a SUPER line here is a frankenstein prompt;
  - no camera-equipment nouns (they get rendered as props in the scene).

On PASS it prints the payload fingerprint (character count + sha256) — the
text sent to the generator must still hash to this. Everything after
validation is transport, not authorship.

Soft reports (warn, never fail): a shot missing an action anchor
("as he/she/they...", "when/while..."); no dynamic-surprise shot at all.
Exit 0 on PASS, 1 on FAIL.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

TOL = 0.051          # chaining / start-at-zero tolerance (one-decimal timecodes)
DURATION_TOL = 0.15  # last shot end vs real video duration

SECTIONS = ["CRITICAL", "CAMERA SEQUENCE", "CAMERA RHYTHM",
            "REAL CAMERA IMPERFECTIONS", "CONTINUITY", "FINAL FEEL"]

# optional sections, allowed only between CRITICAL and CAMERA SEQUENCE, for base
# videos that are not one clean take (built-in jump cuts / burned-in captions)
OPTIONAL_SECTIONS = ["BASE VIDEO STRUCTURE", "BURNED-IN GRAPHICS"]

MIN_SHOT_WARN = 2.0  # cine grammar floor: shots under ~2s read as frenetic, not cinematic

REQUIRED_SENTENCES = [
    "Edit the attached BASE VIDEO.",
    "The generated video must have this exact same duration",
    "filmed simultaneously by",
    "THE PERFORMANCE NEVER CHANGES. ONLY THE CAMERA AND EDITING CHANGE.",
    "Every shot represents the exact chronological moment occurring in the BASE VIDEO.",
    "never restart",
    "no transitions, no morphs",
    "No new dialogue.", "No replacement voice.", "No silent montage.",
    "No new actions, characters or objects.", "No music.", "No subtitles.",
    "No identity drift.", "No slow motion.", "No speed ramps.", "No time remapping.",
    "No camera equipment, rigs or crew visible in frame.",
]

# Grammar belonging to other multi-camera formats: static-angle cutting, camera
# whips, on-screen supers. Any of them here means a frankenstein prompt.
# Each entry is a phrasing unique to those formats -- never a plain
# cinematography term. "extreme high angle" used to sit here and was wrong:
# it is standard vocabulary, and a legitimate high-angle shot failed on it.
# The actual foreign grammar is the cutting phrase, so that is what is banned.
FOREIGN_TOKENS = ["* At [", "From [", "kinetic super", "Kinetic super",
                  "KINETIC SUPERS", "SUPER:",
                  "Whip the camera", "Instantly snap", "Hard cut to a"]

# Only what a real generation actually broke on: "robot arm" rendered an actual robotic
# arm into the scene as a prop (2026-08-18). Standard cinematography vocabulary --
# dolly, travelling, crane, jib, long lens -- generates correctly and is allowed.
RIG_NOUNS = ["robot arm", "robotic arm"]

SHOT_HEADER = re.compile(
    r"^(\d{2}):(\d{2}(?:\.\d)?)[–-](\d{2}):(\d{2}(?:\.\d)?)\s+(?:—|--)\s+(.+?)\s*$")

ANCHOR = re.compile(r"\b(?:as|when|while)\s+(?:he|she|they|his|her|their|the)\b",
                    re.IGNORECASE)

# a standalone ALL-CAPS line that is not a known header is an invented section
# (the observed baseline failure: a word-timed DIALOGUE MAP pasted into the prompt)
CAPS_HEADER = re.compile(r"^[A-Z][A-Z0-9 \-–—&()'/+]{3,50}$")

DYNAMIC = re.compile(r"noticeably dynamic", re.IGNORECASE)

# CRITICAL's opening line: the declared duration the generator is told to match,
# stated twice on purpose (declaration + reinforcement echo)
DURATION_LINE = re.compile(r"The BASE VIDEO is exactly (\d+(?:\.\d+)?) seconds long\.")
DURATION_ECHO = re.compile(r"exact same duration of (\d+(?:\.\d+)?) seconds")


def fail(msg: str):
    print(f"FAIL: {msg}")
    sys.exit(1)


def to_seconds(mm: str, ss: str) -> float:
    return int(mm) * 60 + float(ss)


def main():
    ap = argparse.ArgumentParser(
        description="Structural verifier for cine-multicam-capcut prompts")
    ap.add_argument("prompt", type=Path)
    ap.add_argument("--duration", type=float, required=True,
                    help="real video duration in seconds (from ffprobe/beats.py)")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    text = args.prompt.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    lines = text.split("\n")

    # -- frankenstein guard (checked first: it invalidates everything)
    for tok in FOREIGN_TOKENS:
        if tok in text:
            fail(f"foreign-format token found: {tok!r} — grammar from static-angle "
                 f"cutting, camera-whip or on-screen-supers templates must never be "
                 f"mixed in here (this format carries NO text layer)")

    # -- camera-rig nouns become props in the generated scene
    low = text.lower()
    for noun in RIG_NOUNS:
        if noun in low:
            fail(f"robotic-arm noun found: {noun!r} — naming it renders an actual robotic arm "
                 f"into the scene as a prop (observed 2026-08-18). Validated replacement: "
                 f"'a precision camera move pulls backwards, rises slightly and curves "
                 f"around him'. Other rig words (dolly, crane, travelling, jib) are fine")

    # -- required sections, in order
    positions = {}
    for i, line in enumerate(lines):
        for s in SECTIONS:
            if s not in positions and line.startswith(s):
                positions[s] = i
    for s in SECTIONS:
        if s not in positions:
            fail(f"missing required section: {s}")
    order = [positions[s] for s in SECTIONS]
    if order != sorted(order):
        fail(f"sections out of order (expected {', '.join(SECTIONS)})")

    # -- optional sections: allowed, but only before CAMERA SEQUENCE
    known = SECTIONS + OPTIONAL_SECTIONS
    for i, line in enumerate(lines):
        s = line.strip()
        if s in OPTIONAL_SECTIONS and i > positions["CAMERA SEQUENCE"]:
            fail(f"section {s} must appear before CAMERA SEQUENCE")

    # -- invented sections (e.g. a DIALOGUE MAP transcript) are forbidden
    for line in lines:
        s = line.strip()
        if not s or SHOT_HEADER.match(s):
            continue
        if any(s.startswith(k) for k in known):
            continue
        if CAPS_HEADER.match(s) and not any(c.islower() for c in s):
            fail(f"unknown section header {s!r} — the template has no such section. "
                 f"In particular, never paste the spoken dialogue or a transcript "
                 f"into the prompt: it invites the model to regenerate the speech "
                 f"instead of preserving the source audio")

    # -- the declared duration: present, and equal to the real one
    dm = DURATION_LINE.search(text)
    if not dm:
        fail('CRITICAL must open with "The BASE VIDEO is exactly <N> seconds long." '
             'followed by "The generated video must have this exact same duration" — '
             'the generator receives the target length up front')
    if abs(float(dm.group(1)) - args.duration) > DURATION_TOL:
        fail(f"the prompt declares the video as {dm.group(1)}s but the real duration "
             f"is {args.duration:.1f}s — a stale or invented number fights the "
             f"timecodes and invites truncation or padding")
    de = DURATION_ECHO.search(text)
    if not de:
        fail('the duration reinforcement is missing — the opening line states the '
             'number TWICE: "...exactly <N> seconds long. The generated video must '
             'have this exact same duration of <N> seconds..."')
    if abs(float(de.group(1)) - args.duration) > DURATION_TOL:
        fail(f"the duration echo says {de.group(1)}s but the real duration is "
             f"{args.duration:.1f}s — the two stated numbers must both match the video")

    # -- load-bearing sentences
    for sent in REQUIRED_SENTENCES:
        if sent not in text:
            fail(f"missing required sentence: {sent!r}")

    # -- shot blocks live between CAMERA SEQUENCE and CAMERA RHYTHM
    seq_lines = lines[positions["CAMERA SEQUENCE"] + 1: positions["CAMERA RHYTHM"]]
    shots = []  # (start, end, name, body)
    current = None
    for line in seq_lines:
        m = SHOT_HEADER.match(line)
        if m:
            if current:
                shots.append(current)
            start = to_seconds(m.group(1), m.group(2))
            end = to_seconds(m.group(3), m.group(4))
            current = [start, end, m.group(5), ""]
        elif current is not None:
            current[3] += line + "\n"
    if current:
        shots.append(current)

    if not shots:
        fail("no shot blocks found under CAMERA SEQUENCE "
             "(headers must look like `00:04.2–00:07.6 — SHOT NAME`)")
    if not 4 <= len(shots) <= 8:
        fail(f"shot count {len(shots)} outside the 4-8 range")

    if abs(shots[0][0]) > TOL:
        fail(f"first shot must start at 00:00, not {shots[0][0]:.1f}s")
    for i, (start, end, name, _) in enumerate(shots, 1):
        if not start < end:
            fail(f"shot {i} ({name}) range is not ascending: {start:.1f} -> {end:.1f}")
    for i in range(len(shots) - 1):
        if abs(shots[i][1] - shots[i + 1][0]) > TOL:
            fail(f"shots {i + 1} and {i + 2} do not chain "
                 f"({shots[i][1]:.1f} vs {shots[i + 1][0]:.1f}) — every cut point "
                 f"must be shared by the shots on both sides")
    if abs(shots[-1][1] - args.duration) > DURATION_TOL:
        fail(f"last shot ends at {shots[-1][1]:.1f}s but the video duration is "
             f"{args.duration:.1f}s — the timecodes must sum to the full duration")

    # -- the declared shot count must match reality. Observed failure: a prompt
    # that said "7 distinct shots" while carrying 8 — the model then has two
    # contradictory instructions and picks one on its own.
    for label, pat in (("CAMERA RHYTHM", r"Use (\d+) distinct shots"),
                       ("CONTINUITY", r"Imagine (\d+) real cameras")):
        m = re.search(pat, text)
        if not m:
            fail(f"{label} does not declare the shot count "
                 f"(expected a phrase matching {pat!r})")
        if int(m.group(1)) != len(shots):
            fail(f"{label} declares {m.group(1)} shots but CAMERA SEQUENCE carries "
                 f"{len(shots)} — the two must agree or the model gets contradictory "
                 f"instructions")

    durations = [round(end - start, 1) for start, end, _, _ in shots]
    if len(set(durations)) == 1:
        fail(f"all {len(shots)} shots have equal durations ({durations[0]}s) — "
             f"the rhythm rule requires uneven durations")

    dynamic_shots = [i + 1 for i, (_, _, name, body) in enumerate(shots)
                     if DYNAMIC.search(name + " " + body)]
    if len(dynamic_shots) > 1:
        fail(f"more than one dynamic-surprise shot (shots {dynamic_shots}) — "
             f"the contrast rule allows at most one")

    warnings = []
    for i, (start, end, name, _) in enumerate(shots, 1):
        if end - start < MIN_SHOT_WARN - 0.05:
            warnings.append(f"shot {i} ({name}) runs only {end - start:.1f}s — "
                            f"under ~{MIN_SHOT_WARN:.0f}s a shot reads as frenetic, "
                            f"not cinematic; merge it or stretch it unless deliberate")
    for i, (_, _, name, body) in enumerate(shots, 1):
        if not ANCHOR.search(body):
            warnings.append(f"shot {i} ({name}) has no action anchor "
                            f"('as he...', 'while she...') — double-anchoring "
                            f"timecodes to actions makes cuts land better")
    if not dynamic_shots:
        warnings.append("no dynamic-surprise shot — fine if chosen deliberately "
                        "at the checkpoint")

    print("PASS: structural invariants hold")
    # The payload fingerprint. Everything after validation is transport, not
    # authorship: the text sent to the generator must still hash to this.
    # Observed failure (2026-08-18): a host agent condensed the validated prompt
    # into one paragraph before calling the model, and reported it as "verified".
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    print(f"payload: {len(text)} characters, sha256:{digest}")
    print(f"shots: {len(shots)}, total {shots[-1][1]:.1f}s "
          f"(video {args.duration:.1f}s), durations {durations}")
    for i, (start, end, name, _) in enumerate(shots, 1):
        tag = "  <- dynamic surprise" if i in dynamic_shots else ""
        print(f"  {i}. {start:5.1f} -> {end:5.1f}  ({end - start:3.1f}s)  {name}{tag}")
    for w in warnings:
        print(f"WARNING: {w}")
    sys.exit(0)


if __name__ == "__main__":
    main()
