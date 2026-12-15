"""Shared pieces for qa.py and its check modules (qa_text, qa_motion, qa_sound, qa_lint)."""
from __future__ import annotations

from dataclasses import dataclass

STATUSES = ("PASS", "WARN", "FAIL", "SKIP")


@dataclass
class Result:
    check: str
    target: str
    status: str  # PASS, WARN, FAIL or SKIP. WARN is a heuristic flag: it prints, it never fails the run.
    detail: str

    def line(self) -> str:
        return f"{self.check} {self.target}: {self.status} {self.detail}"


def qa_conf(tl: dict, section: str, defaults: dict) -> dict:
    """timeline.json "qa": {"<section>": {...}} merged over the check's defaults."""
    out = dict(defaults)
    out.update(((tl.get("qa") or {}).get(section) or {}))
    return out
