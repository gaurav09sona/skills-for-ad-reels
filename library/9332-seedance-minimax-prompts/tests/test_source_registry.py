"""Source registry tests: loading, recency checks, graceful degradation."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
import yaml

from ai_video_director import source_registry


def _write_sources(base, filename, entries) -> None:
    base.mkdir(parents=True, exist_ok=True)
    (base / filename).write_text(yaml.safe_dump({"sources": entries}), encoding="utf-8")


def test_list_official_and_third_party(tmp_path) -> None:
    _write_sources(
        tmp_path,
        source_registry.OFFICIAL_SOURCES_FILE,
        [{"name": "Seedance docs", "url": "https://example.com/sd", "verified_at": "2026-08-01"}],
    )
    _write_sources(
        tmp_path,
        source_registry.THIRD_PARTY_SOURCES_FILE,
        [{"name": "fal.ai", "url": "https://fal.ai", "verified_at": "2026-08-10"}],
    )

    official = source_registry.list_official(base_dir=tmp_path)
    third_party = source_registry.list_third_party(base_dir=tmp_path)

    assert [e["name"] for e in official] == ["Seedance docs"]
    assert [e["name"] for e in third_party] == ["fal.ai"]


def test_third_party_sources_key_is_supported(tmp_path) -> None:
    (tmp_path / source_registry.THIRD_PARTY_SOURCES_FILE).write_text(
        yaml.safe_dump(
            {
                "third_party_sources": [
                    {
                        "name": "community-wrapper",
                        "url": "https://example.com/wrapper",
                        "verified_at": "2026-08-19",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    assert [e["name"] for e in source_registry.list_third_party(base_dir=tmp_path)] == [
        "community-wrapper"
    ]


def test_missing_files_warn_not_crash(tmp_path) -> None:
    with pytest.warns(UserWarning, match="missing"):
        assert source_registry.list_official(base_dir=tmp_path) == []
    with pytest.warns(UserWarning, match="missing"):
        assert source_registry.list_third_party(base_dir=tmp_path) == []


def test_recency_flags_old_checked_at(tmp_path) -> None:
    today = date(2026, 8, 19)
    old = (today - timedelta(days=90)).isoformat()
    fresh = (today - timedelta(days=10)).isoformat()
    _write_sources(
        tmp_path,
        source_registry.OFFICIAL_SOURCES_FILE,
        [
            {"name": "old-entry", "url": "https://example.com/old", "verified_at": old},
            {"name": "fresh-entry", "url": "https://example.com/new", "verified_at": fresh},
        ],
    )

    stale = source_registry.check_recency(max_age_days=60, today=today, base_dir=tmp_path)

    names = [e["name"] for e in stale]
    assert names == ["old-entry"]
    assert "older than 60 days" in stale[0]["staleness_reason"]
    assert stale[0]["registry_file"] == source_registry.OFFICIAL_SOURCES_FILE


def test_recency_flags_missing_verified_at(tmp_path) -> None:
    _write_sources(
        tmp_path,
        source_registry.THIRD_PARTY_SOURCES_FILE,
        [{"name": "no-date", "url": "https://example.com/x"}],
    )

    stale = source_registry.check_recency(today=date(2026, 8, 19), base_dir=tmp_path)

    assert [e["name"] for e in stale] == ["no-date"]
    assert "missing" in stale[0]["staleness_reason"]


def test_recency_empty_when_all_fresh(tmp_path) -> None:
    today = date(2026, 8, 19)
    _write_sources(
        tmp_path,
        source_registry.OFFICIAL_SOURCES_FILE,
        [{"name": "fresh", "url": "https://example.com/f", "verified_at": today.isoformat()}],
    )
    _write_sources(tmp_path, source_registry.THIRD_PARTY_SOURCES_FILE, [])

    assert source_registry.check_recency(today=today, base_dir=tmp_path) == []


def test_recency_tolerates_list_shaped_files(tmp_path) -> None:
    tmp_path.mkdir(exist_ok=True)
    (tmp_path / source_registry.OFFICIAL_SOURCES_FILE).write_text(
        yaml.safe_dump([{"name": "plain-list", "url": "https://example.com/l"}]),
        encoding="utf-8",
    )
    entries = source_registry.list_official(base_dir=tmp_path)
    assert [e["name"] for e in entries] == ["plain-list"]


def test_markdown_table_renders_entries() -> None:
    entries = [
        {
            "name": "Seedance docs",
            "url": "https://example.com/sd",
            "verified_at": date(2026, 8, 1),
            "evidence_level": "official-doc",
            "notes": "primary reference",
        },
        {"name": "Sparse entry"},
    ]
    table = source_registry.markdown_table(entries)

    lines = table.splitlines()
    assert lines[0].startswith("| Name |")
    assert "Seedance docs" in lines[2]
    assert "2026-08-01" in lines[2]
    assert "Sparse entry" in lines[3]
    assert "—" in lines[3]
