"""Evals subsystem for ai-video-director.

Run the evaluation suite with (from the repo root, venv activated):

    python -m evals.runner

The runner loads the rubric from ``evals/rubric.md``, executes every case in
``evals/cases/``, and prints a PASS/FAIL table. It exits nonzero when any
case does not behave as expected.
"""

__version__ = "0.1.0"
