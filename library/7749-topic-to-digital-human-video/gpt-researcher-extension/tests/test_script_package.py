from pathlib import Path

import pytest

from backend.server.script_package import (
    build_visual_plan,
    generate_script_package,
    select_visual_sources,
)


def sample_research():
    return {
        "status": "partial",
        "verification_summary": "部分确认",
        "topic": "韩国股市暴跌",
        "sources": [
            {
                "id": "S1",
                "title": "Official",
                "url": "https://krx.co.kr/story",
                "source_type": "official",
            },
            {
                "id": "S2",
                "title": "Media",
                "url": "https://reuters.com/story",
                "source_type": "major_media",
            },
            {
                "id": "S3",
                "title": "Duplicate host",
                "url": "https://reuters.com/second",
                "source_type": "major_media",
            },
            {
                "id": "S4",
                "title": "Unsafe",
                "url": "http://127.0.0.1/private",
                "source_type": "web",
            },
        ],
        "evidence_cards": [
            {"claim": "KOSPI下跌", "source_ids": ["S1", "S2"]},
        ],
        "scripts": [
            {
                "version": "故事叙事版",
                "title": "故事",
                "script": "口播正文",
                "supporting_sources": ["S2", "S1"],
            }
        ],
    }


def test_visual_source_selection_prefers_supported_and_rejects_local_urls():
    selected = select_visual_sources(sample_research(), 3)

    assert [source["id"] for source in selected] == ["S1", "S2", "S3"]
    assert all(source["id"] != "S4" for source in selected)


def test_visual_plan_maps_evidence_to_middle_timeline():
    research = sample_research()
    plan = build_visual_plan(research, research["sources"][:2], 90)

    assert plan[0]["claim"] == "KOSPI下跌"
    assert plan[0]["start_seconds"] == 13.0
    assert plan[-1]["end_seconds"] == 74.0


@pytest.mark.asyncio
async def test_package_writes_report_scripts_and_skipped_visuals(tmp_path: Path):
    async def fake_generator(_request):
        return sample_research()

    result = await generate_script_package(
        {
            "topic": "韩国股市暴跌",
            "hypotheses": [],
            "audience": "普通用户",
            "duration_seconds": 90,
            "script_count": 3,
            "max_sources": 10,
            "include_visuals": False,
            "visual_count": 2,
            "screenshot_timeout_seconds": 10,
        },
        generator=fake_generator,
        output_root=tmp_path,
    )

    package = Path(result["package_dir"])
    assert (package / "report.json").is_file()
    assert (package / "report.md").is_file()
    assert (package / "visual-plan.json").is_file()
    assert list(package.glob("script-*.txt"))
    assert result["visual_assets"][0]["capture_status"] == "skipped"


@pytest.mark.asyncio
async def test_unverified_package_does_not_capture_visuals(tmp_path: Path):
    async def fake_generator(_request):
        return {**sample_research(), "status": "not_verified", "scripts": []}

    result = await generate_script_package(
        {
            "topic": "无法核实的事件",
            "hypotheses": [],
            "audience": "普通用户",
            "duration_seconds": 90,
            "script_count": 3,
            "max_sources": 10,
            "include_visuals": True,
            "visual_count": 2,
            "screenshot_timeout_seconds": 10,
        },
        generator=fake_generator,
        output_root=tmp_path,
    )

    assert result["visual_assets"] == []
    assert result["package_metrics"]["screenshot_requested"] == 0
