"""
Run the Resolve-safety validator against every example file and confirm
each produces the expected outcome.

Good files must validate cleanly. Bad files must fail with a problem message
that mentions the expected substring.

Usage:
    python3 test_validator.py

Exit code is 0 if all expectations match, 1 otherwise.

This doubles as a regression test for the validator: if you change the
validator, run this to confirm it still catches every documented failure mode.
"""
from __future__ import annotations
import pathlib
import sys
from typing import List, Tuple

import opentimelineio as otio

from validator import validate_for_resolve, ValidationError


HERE = pathlib.Path(__file__).parent
TIMELINE_RATE = 24.0


# (filename, expected_outcome, expected_problem_substring)
#   expected_outcome is "good" or "bad"
#   for "good", expected_problem_substring is None
#   for "bad", validator must produce at least one problem containing the substring
EXPECTATIONS: List[Tuple[str, str, str | None]] = [
    ("good_simple.otio",                "good", None),
    ("good_resolve_safe.otio",          "good", None),
    ("bad_lowercase_track_kind.otio",   "bad",  "invalid kind"),
    ("bad_bare_windows_path.otio",      "bad",  "bare path"),
    ("bad_mixed_rates.otio",            "bad",  "does not match timeline rate"),
    ("bad_negative_duration.otio",      "bad",  "negative duration"),
    ("bad_zero_rate.otio",              "bad",  "rate"),
    ("bad_transition_overrun.otio",     "bad",  "in_offset"),
    ("bad_adjacent_transitions.otio",   "bad",  "adjacent"),
    ("bad_empty_track.otio",            "bad",  "empty"),
    ("bad_invalid_marker_color.otio",   "bad",  "invalid"),
]


GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"


def run_one(filename: str, expected_outcome: str, expected_substring: str | None):
    path = HERE / filename
    if not path.exists():
        return False, f"missing file: {path}"

    try:
        timeline = otio.adapters.read_from_file(str(path))
    except Exception as e:
        return False, f"failed to load OTIO: {e}"

    try:
        validate_for_resolve(timeline, expected_rate=TIMELINE_RATE)
    except ValidationError as e:
        if expected_outcome == "good":
            return False, f"expected to validate, but got {len(e.problems)} problem(s):\n      " + "\n      ".join(e.problems)
        # expected_outcome == "bad" — confirm substring present in any problem
        joined = " | ".join(e.problems)
        if expected_substring and expected_substring.lower() not in joined.lower():
            return False, (
                f"failed validation as expected, but no problem mentioned "
                f"{expected_substring!r}.\n      Problems: {joined}"
            )
        return True, f"correctly rejected ({len(e.problems)} problem(s))"

    # Validator passed.
    if expected_outcome == "bad":
        return False, "expected validation to fail, but it passed"
    return True, "validated cleanly"


def main() -> int:
    print(f"Running {len(EXPECTATIONS)} validator checks against examples in {HERE}\n")
    n_pass = n_fail = 0
    for filename, outcome, substring in EXPECTATIONS:
        ok, message = run_one(filename, outcome, substring)
        tag = f"{GREEN}PASS{RESET}" if ok else f"{RED}FAIL{RESET}"
        outcome_color = YELLOW if outcome == "bad" else GREEN
        print(f"  [{tag}] {filename:<38} (expected: {outcome_color}{outcome}{RESET}) — {message}")
        if ok:
            n_pass += 1
        else:
            n_fail += 1

    print()
    if n_fail == 0:
        print(f"{GREEN}All {n_pass} checks passed.{RESET}")
        return 0
    else:
        print(f"{RED}{n_fail} of {n_pass + n_fail} checks failed.{RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
