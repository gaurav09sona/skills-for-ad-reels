"""Guardrails for the public, copy-ready prompt catalog."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "prompts"


def _text(path: str) -> str:
    return (PROMPTS / path).read_text(encoding="utf-8")


def test_prompt_catalog_has_two_large_model_specific_collections() -> None:
    seedance = _text("catalogs/seedance-2.5.md")
    h3 = _text("catalogs/minimax-h3.md")

    assert seedance.count("### ") >= 50
    assert h3.count("### ") >= 50
    assert seedance.count("### ") + h3.count("### ") >= 100


def test_seedance_catalog_covers_supported_modes() -> None:
    text = _text("catalogs/seedance-2.5.md")
    for mode in ("文生视频", "图生视频", "视频延长", "视频编辑", "参考再创作"):
        assert mode in text


def test_h3_catalog_covers_supported_modes() -> None:
    text = _text("catalogs/minimax-h3.md")
    for mode in ("Text to Video", "First Frame", "Last Frame", "First and Last Frame", "Ref2VA"):
        assert mode in text


def test_catalog_is_discoverable_from_chinese_root_readme() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    index = _text("README.md")
    assert "prompts/README.md" in readme
    assert "catalogs/seedance-2.5.md" in index
    assert "catalogs/minimax-h3.md" in index
    assert "CONTENT_POLICY.md" in index
