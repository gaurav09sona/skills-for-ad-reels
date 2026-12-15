"""Source registry: loads and reports on sources/*.yaml.

Two files are expected (written by the facts pipeline):
- sources/official-sources.yaml     — vendor documentation and demos
- sources/third-party-providers.yaml — third-party providers and reports

Each file is either a top-level list of entries or a mapping with a ``sources``
or ``third_party_sources`` list. Every entry should carry: name, url, and
verified_at (YYYY-MM-DD).
Missing files produce warnings, never crashes, so this module works before the
facts pipeline has delivered anything.
"""

from __future__ import annotations

import warnings
from datetime import date
from pathlib import Path

import yaml

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_SOURCES_DIR = _REPO_ROOT / "sources"

OFFICIAL_SOURCES_FILE = "official-sources.yaml"
THIRD_PARTY_SOURCES_FILE = "third-party-providers.yaml"


def _sources_dir(base_dir: str | Path | None) -> Path:
    return Path(base_dir) if base_dir is not None else _DEFAULT_SOURCES_DIR


def _load_entries(path: Path) -> list[dict]:
    """Load one sources file, tolerating absence and shape variation."""
    if not path.is_file():
        warnings.warn(
            f"Source registry file missing: {path}. Returning an empty list.",
            stacklevel=2,
        )
        return []
    with path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    if data is None:
        return []
    if isinstance(data, dict):
        mapping = data
        data = mapping.get("sources")
        if data is None:
            data = mapping.get("third_party_sources", [])
    if not isinstance(data, list):
        warnings.warn(
            f"{path} did not parse to a list of sources; returning an empty list.",
            stacklevel=2,
        )
        return []
    return [entry for entry in data if isinstance(entry, dict)]


def list_official(base_dir: str | Path | None = None) -> list[dict]:
    """Return all official source entries."""
    return _load_entries(_sources_dir(base_dir) / OFFICIAL_SOURCES_FILE)


def list_third_party(base_dir: str | Path | None = None) -> list[dict]:
    """Return all third-party provider entries."""
    return _load_entries(_sources_dir(base_dir) / THIRD_PARTY_SOURCES_FILE)


def _parse_verified_at(entry: dict) -> date | None:
    raw = entry.get("verified_at")
    if raw is None:
        return None
    if isinstance(raw, date):
        return raw
    try:
        return date.fromisoformat(str(raw))
    except ValueError:
        return None


def check_recency(
    max_age_days: int = 60,
    today: date | None = None,
    base_dir: str | Path | None = None,
) -> list[dict]:
    """Return entries whose verified_at is missing or older than max_age_days.

    Each returned entry is annotated with ``staleness_reason`` and its origin
    file under ``registry_file`` so docs can point maintainers at the fix.
    """
    if today is None:
        today = date.today()
    stale: list[dict] = []
    files = (OFFICIAL_SOURCES_FILE, THIRD_PARTY_SOURCES_FILE)
    for filename in files:
        for entry in _load_entries(_sources_dir(base_dir) / filename):
            verified = _parse_verified_at(entry)
            if verified is None:
                reason = "missing or unparsable verified_at"
            elif (today - verified).days > max_age_days:
                reason = f"verified_at {verified.isoformat()} is older than {max_age_days} days"
            else:
                continue
            flagged = dict(entry)
            flagged["staleness_reason"] = reason
            flagged["registry_file"] = filename
            stale.append(flagged)
    return stale


def markdown_table(entries: list[dict]) -> str:
    """Render source entries as a Markdown table for docs.

    Columns: name, url, verified_at, evidence_level, notes. Missing values
    render as an em dash.
    """
    header = (
        "| Name | URL | Verified | Evidence | Notes |\n"
        "| --- | --- | --- | --- | --- |"
    )
    rows = []
    for entry in entries:
        name = str(entry.get("name") or "—")
        url = str(entry.get("url") or "—")
        verified = entry.get("verified_at")
        verified_text = verified.isoformat() if isinstance(verified, date) else str(verified or "—")
        evidence = str(entry.get("evidence_level") or "—")
        notes = str(entry.get("notes") or "—")
        rows.append(f"| {name} | {url} | {verified_text} | {evidence} | {notes} |")
    return "\n".join([header, *rows])
