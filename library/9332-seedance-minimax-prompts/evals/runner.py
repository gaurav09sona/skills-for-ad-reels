"""Evals runner: execute every case in evals/cases/ against the rubric.

Usage (from the repo root, with the venv activated):

    python -m evals.runner

For each case the runner:

1. loads the rubric criteria from ``evals/rubric.md``,
2. validates the spec via ``ai_video_director.validators.validate_spec``,
3. compiles it via ``ai_video_director.router.route`` (pass cases) or the
   direct model compiler (fail cases, asserting the expected error
   substring),
4. checks duration caps per model (from ``models/<model>/capability.yaml``
   via ``load_model_constraints``, mirrored in the constants below),
5. compares the compiled prompt against ``evals/expected/<id>.txt``
   (round-trip determinism).

The runner adds the repo root and ``src/`` to ``sys.path`` itself so it
works from any working directory; no other file needs modification.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
for _path in (str(REPO_ROOT), str(REPO_ROOT / "src")):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import yaml  # noqa: E402

from ai_video_director.router import get_compiler, route  # noqa: E402
from ai_video_director.validators import (  # noqa: E402
    ValidationError,
    load_model_constraints,
    validate_spec,
)

EVALS_DIR = REPO_ROOT / "evals"
CASES_DIR = EVALS_DIR / "cases"
EXPECTED_DIR = EVALS_DIR / "expected"
RUBRIC_PATH = EVALS_DIR / "rubric.md"

# ---------------------------------------------------------------------------
# Model constraint mirrors.
#
# These values mirror models/seedance-2.5/constraints.yaml and
# models/minimax-h3/constraints.yaml (checked 2026-08-19):
#   - seedance-2.5: max_duration_per_generation = 30 seconds
#   - minimax-h3:   duration_hard_limit = 4-15 seconds
#   - minimax-h3:   ref2va_file_limits = <= 9 images, <= 3 videos,
#                   <= 3 audio, <= 12 files total
# The runner also reads the live capability files through
# load_model_constraints() for the duration caps; the mirrors below cover
# the reference-count rules that the capability files express in prose.
# ---------------------------------------------------------------------------
SEEDANCE_MAX_DURATION = 30.0
H3_MIN_DURATION = 4.0
H3_MAX_DURATION = 15.0
REF2VA_MAX_IMAGES = 9
REF2VA_MAX_VIDEOS = 3
REF2VA_MAX_AUDIO = 3
REF2VA_MAX_FILES = 12

# Known franchises, brands and celebrities that must never appear in prompt
# content (rubric C-4: no movie/TV/brand IP, no celebrities). Matched with
# word boundaries against subject/action/scene/frame/audio text.
_IP_BLOCKLIST = (
    "disney",
    "marvel",
    "star wars",
    "harry potter",
    "pokemon",
    "mickey mouse",
    "batman",
    "superman",
    "spider-man",
    "avengers",
    "nike",
    "adidas",
    "coca-cola",
    "pepsi",
    "mcdonald's",
    "starbucks",
    "gucci",
    "louis vuitton",
    "rolex",
    "ferrari",
    "porsche",
    "tesla",
    "iphone",
    "netflix",
    "tiktok",
    "instagram",
    "youtube",
    "openai",
    "chatgpt",
    "taylor swift",
    "beyonce",
    "rihanna",
    "tom cruise",
    "leonardo dicaprio",
    "kanye west",
    "ariana grande",
)


def load_rubric() -> list[dict]:
    """Parse the machine-readable criteria table from evals/rubric.md.

    Returns one dict per criterion: ``{id, name, weight}``.
    """
    text = RUBRIC_PATH.read_text(encoding="utf-8")
    criteria: list[dict] = []
    for line in text.splitlines():
        match = re.match(r"^\|\s*(C-\d+)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|", line)
        if match:
            criteria.append(
                {
                    "id": match.group(1),
                    "name": match.group(2).strip(),
                    "weight": int(match.group(3)),
                }
            )
    return criteria


def load_cases() -> list[dict]:
    """Load every evaluation case from evals/cases/*.yaml."""
    cases: list[dict] = []
    for path in sorted(CASES_DIR.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"eval case {path.name} is not a mapping")
        data["_file"] = path.name
        cases.append(data)
    return cases


def check_duration_caps(model: str, duration: float) -> str | None:
    """Return an error string when duration violates the model's caps.

    Caps come from ``models/<model>/capability.yaml`` via
    ``load_model_constraints()``; the module-level mirrors document the
    same values (see models/*/constraints.yaml).
    """
    constraints = load_model_constraints(model)
    max_duration = float(constraints["max_duration_seconds"])
    min_duration = constraints.get("min_duration_seconds")
    if min_duration is not None and duration < float(min_duration):
        return f"duration {duration:g}s below {model} minimum {min_duration:g}s"
    if duration > max_duration:
        return f"duration {duration:g}s exceeds {model} maximum {max_duration:g}s"
    return None


def check_ref2va_counts(spec: dict) -> str | None:
    """Return an error string when a ref2va spec exceeds the official limits."""
    refs = spec.get("references") or {}
    images = refs.get("images") or []
    videos = refs.get("videos") or []
    audio = refs.get("audio") or []
    total = len(images) + len(videos) + len(audio)
    if len(images) > REF2VA_MAX_IMAGES:
        return f"ref2va: {len(images)} images > {REF2VA_MAX_IMAGES}"
    if len(videos) > REF2VA_MAX_VIDEOS:
        return f"ref2va: {len(videos)} videos > {REF2VA_MAX_VIDEOS}"
    if len(audio) > REF2VA_MAX_AUDIO:
        return f"ref2va: {len(audio)} audio clips > {REF2VA_MAX_AUDIO}"
    if total > REF2VA_MAX_FILES:
        return f"ref2va: {total} files > {REF2VA_MAX_FILES}"
    return None


def check_evidence(spec: dict) -> str | None:
    """Return an error string when the evidence block is not disciplined."""
    evidence = spec.get("evidence")
    if not isinstance(evidence, dict):
        return "missing evidence block"
    checked_at = evidence.get("checked_at")
    if checked_at != "2026-08-19":
        return f"evidence.checked_at is {checked_at!r}, expected '2026-08-19'"
    source_url = evidence.get("source_url")
    if not isinstance(source_url, str) or not source_url.startswith("http"):
        return "evidence.source_url missing or not a URL"
    level = evidence.get("evidence_level")
    if level not in ("official-doc", "official-demo", "third-party", "unverified"):
        return f"evidence.evidence_level invalid: {level!r}"
    return None


def _text_fields(spec: dict) -> list[str]:
    """Collect the free-text fields that must stay free of IP content."""
    fields: list[object] = [spec.get("subject"), spec.get("action")]
    scene = spec.get("scene")
    if isinstance(scene, dict):
        fields.extend(
            [
                scene.get("setting"),
                scene.get("description"),
                scene.get("lighting"),
                scene.get("mood"),
                scene.get("tone"),
            ]
        )
    fields.extend(
        [spec.get("first_frame"), spec.get("last_frame"), spec.get("continuity")]
    )
    audio = spec.get("audio")
    if isinstance(audio, dict):
        fields.extend(audio.values())
    return [str(field) for field in fields if isinstance(field, str)]


def check_prompt_quality(spec: dict, request: dict) -> list[str]:
    """Return a list of prompt-quality problems (rubric C-4)."""
    problems: list[str] = []

    subject = spec.get("subject")
    if not isinstance(subject, str) or not subject.strip():
        problems.append("subject missing or empty")
    if not spec.get("action"):
        problems.append("action missing")

    camera = spec.get("camera")
    if not isinstance(camera, dict) or not any(
        isinstance(camera.get(key), str) and camera[key].strip()
        for key in ("movement", "angle", "lens", "lens_character", "shot_size")
    ):
        problems.append("camera language missing")

    audio = spec.get("audio")
    if not isinstance(audio, dict) or not any(
        isinstance(audio.get(key), str) and audio[key].strip()
        for key in (
            "dialogue",
            "ambient",
            "sound_design",
            "sound_effects",
            "sfx",
            "music",
            "music_style",
        )
    ):
        problems.append("audio intent missing")

    prompt = request.get("prompt", "")
    model = spec.get("model")
    if model == "seedance-2.5" and "Audio:" not in prompt:
        problems.append(
            "Seedance prompt lacks an Audio: line (audio-video joint generation)"
        )
    if model == "minimax-h3" and (
        "overall_soundscape" not in prompt or "non_diegetic_music" not in prompt
    ):
        problems.append(
            "H3 prompt lacks overall_soundscape / non_diegetic_music "
            "(native 32 kHz stereo audio)"
        )

    text = " ".join(_text_fields(spec)).lower()
    for name in _IP_BLOCKLIST:
        if re.search(rf"\b{re.escape(name)}\b", text):
            problems.append(f"IP/celebrity/brand term found: {name}")

    refs = spec.get("references")
    if isinstance(refs, dict):
        for kind in ("images", "videos", "audio"):
            for asset in refs.get(kind) or []:
                if not isinstance(asset, dict):
                    continue
                path = asset.get("path")
                if not isinstance(path, str) or not path.strip():
                    problems.append(f"reference {asset.get('id')!r} has no path")
                elif path.startswith(("http://", "https://")):
                    problems.append(
                        f"reference {asset.get('id')!r} uses an external URL "
                        "without license attribution"
                    )
    return problems


def check_determinism(case: dict, request: dict) -> str | None:
    """Return an error string when round-trip determinism fails (rubric C-5)."""
    expected_path = EXPECTED_DIR / f"{case['id']}.txt"
    if not expected_path.is_file():
        return f"missing expected file {expected_path.name}"
    expected = expected_path.read_text(encoding="utf-8")
    prompt = request.get("prompt", "")
    if prompt != expected:
        return "compiled prompt differs from evals/expected/<id>.txt"
    second = route(case["spec"])
    if second.get("prompt") != prompt:
        return "compiler is not deterministic (two compiles differ)"
    return None


def _run_pass_case(case: dict) -> tuple[bool, list[str], int]:
    """Run a case expected to pass; score = sum of passed criterion weights."""
    spec = case["spec"]
    model = spec["model"]
    details: list[str] = []
    failures: list[str] = []
    score = 0

    # C-1 schema compliance (weight 20).
    try:
        validate_spec(spec)
        score += 20
        details.append("C-1 schema-compliance: PASS")
    except ValidationError as exc:
        failures.append(f"C-1 schema-compliance: {exc}")

    # C-2 model constraint compliance (weight 20).
    duration = float(spec["duration_seconds"])
    cap_error = check_duration_caps(model, duration)
    ref_error = check_ref2va_counts(spec) if spec.get("mode") == "ref2va" else None
    try:
        request = route(spec)
        if cap_error is None and ref_error is None:
            score += 20
            details.append("C-2 model-constraint-compliance: PASS")
        else:
            failures.append(f"C-2 model-constraint-compliance: {cap_error or ref_error}")
    except ValidationError as exc:
        failures.append(f"C-2 model-constraint-compliance: {exc}")
        request = None

    # C-3 evidence discipline (weight 15).
    evidence_error = check_evidence(spec)
    if evidence_error is None:
        score += 15
        details.append("C-3 evidence-discipline: PASS")
    else:
        failures.append(f"C-3 evidence-discipline: {evidence_error}")

    # C-4 prompt quality (weight 25).
    if request is not None:
        quality_errors = check_prompt_quality(spec, request)
    else:
        quality_errors = ["no compiled request"]
    if not quality_errors:
        score += 25
        details.append("C-4 prompt-quality: PASS")
    else:
        failures.append("C-4 prompt-quality: " + "; ".join(quality_errors))

    # C-5 round-trip determinism (weight 20).
    if request is not None:
        determinism_error = check_determinism(case, request)
        if determinism_error is None:
            score += 20
            details.append("C-5 round-trip-determinism: PASS")
        else:
            failures.append(f"C-5 round-trip-determinism: {determinism_error}")
    else:
        failures.append("C-5 round-trip-determinism: no compiled request")

    return (not failures), details + failures, score


def _run_fail_case(case: dict) -> tuple[bool, list[str], int]:
    """Run a case expected to be rejected; score is 100 on correct rejection."""
    spec = case["spec"]
    model = spec["model"]
    substring = case.get("expected_error_substring")
    if not substring:
        return False, ["fail case must declare expected_error_substring"], 0

    error: Exception | None = None
    try:
        validate_spec(spec)
    except ValidationError as exc:
        error = exc
    if error is None:
        # Schema-valid but model-invalid: exercise the compiler directly.
        try:
            get_compiler(model)(spec, None)
        except ValueError as exc:
            error = exc
    if error is None:
        return (
            False,
            [f"expected rejection containing {substring!r}, but spec compiled without error"],
            0,
        )
    message = str(error)
    if substring not in message:
        return False, [f"expected error containing {substring!r}, got: {message}"], 0
    return True, [f"rejected as expected ({substring!r})"], 100


def run_case(case: dict) -> tuple[bool, list[str], int]:
    """Run one case against the rubric.

    Returns ``(behaves_as_expected, details, score)``. For pass cases the
    score is the sum of the weights of the criteria that passed; for fail
    cases it is 100 when the spec was rejected with the expected error and
    0 otherwise.
    """
    expected = case.get("expected_outcome")
    if expected == "pass":
        return _run_pass_case(case)
    if expected == "fail":
        return _run_fail_case(case)
    return False, [f"expected_outcome must be 'pass' or 'fail', got {expected!r}"], 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns the process exit code."""
    parser = argparse.ArgumentParser(description="Run the evals suite.")
    parser.add_argument("--case", help="run only this case id (optional)")
    args = parser.parse_args(argv)

    criteria = load_rubric()
    cases = load_cases()
    if args.case:
        cases = [case for case in cases if case["id"] == args.case]
        if not cases:
            print(f"no case with id {args.case!r}")
            return 2

    print(f"Rubric: {len(criteria)} criteria loaded from evals/rubric.md")
    for criterion in criteria:
        print(f"  {criterion['id']} {criterion['name']} (weight {criterion['weight']})")
    print()

    header = f"{'CASE':<32} {'MODEL':<12} {'MODE':<16} {'EXPECTED':<8} {'RESULT':<6} SCORE"
    print(header)
    print("-" * len(header))

    failed = 0
    for case in cases:
        ok, details, score = run_case(case)
        result = "PASS" if ok else "FAIL"
        if not ok:
            failed += 1
        print(
            f"{case['id']:<32} {case['model']:<12} {case['mode']:<16} "
            f"{case['expected_outcome']:<8} {result:<6} {score}/100"
        )
        for detail in details:
            print(f"    - {detail}")

    print()
    total = len(cases)
    print(f"{total - failed}/{total} cases behaved as expected")
    if failed:
        print(f"FAILED: {failed} case(s) did not behave as expected")
        return 1
    print("All evals cases passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
