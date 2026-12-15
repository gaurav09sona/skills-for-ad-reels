from types import SimpleNamespace

import pytest

import backend.server.fast_script as fast_script_module
from backend.server.fast_script import (
    build_fast_search_queries,
    collect_duckduckgo_sources,
    generate_fast_scripts,
    parse_fast_script_response,
)


def test_fast_queries_are_bounded_and_include_hypothesis():
    queries = build_fast_search_queries("某行业价格为什么暴跌", ["杠杆放大跌幅"])

    assert len(queries) == 4
    assert queries[0] == "某行业价格为什么暴跌"
    assert "杠杆放大跌幅" in queries[-1]


def test_kospi_queries_expand_across_media_and_korean_sources_without_inventing_dates():
    queries = build_fast_search_queries("韩国最近股灾为什么这么严重", [])

    assert len(queries) == 4
    assert any("Reuters" in query and "Bloomberg" in query for query in queries)
    assert any("코스피" in query for query in queries)
    assert any("krx.co.kr" in query for query in queries)
    assert not any("July 28 29" in query for query in queries)


@pytest.mark.asyncio
async def test_parallel_search_deduplicates_urls(monkeypatch):
    class FakeDuckduckgo:
        def __init__(self, query):
            self.query = query

        def search(self, max_results):
            return [
                {
                    "title": "Repeated",
                    "href": "https://example.com/story?utm_source=test",
                    "body": self.query,
                },
                {
                    "title": self.query,
                    "href": f"https://example.com/{len(self.query)}",
                    "body": "snippet",
                },
            ]

    monkeypatch.setattr(fast_script_module, "Duckduckgo", FakeDuckduckgo)
    queries, sources = await collect_duckduckgo_sources("topic", [], 10)

    assert len(queries) == 4
    assert sum(source["title"] == "Repeated" for source in sources) == 1
    assert sources[0]["id"] == "S1"


def test_parse_fast_response_adds_duration_and_enforces_rejection():
    response = """{
      "status": "verified",
      "verification_summary": "已核验",
      "evidence_cards": [{"claim": "事实", "source_ids": ["S1", "S2"]}],
      "angles": [],
      "scripts": [{"version": "事实解释版", "script": "这是口播正文", "supporting_sources": ["S1"]}]
    }"""
    parsed = parse_fast_script_response(response, duration_seconds=90, script_count=3)

    assert parsed["scripts"][0]["character_count"] == 6
    assert parsed["scripts"][0]["target_duration_seconds"] == 90

    rejected = parse_fast_script_response(
        '{"status":"not_verified","scripts":[{"script":"不应保留"}]}',
        duration_seconds=90,
        script_count=3,
    )
    assert rejected["scripts"] == []


@pytest.mark.asyncio
async def test_generate_fast_scripts_uses_one_llm_call(monkeypatch):
    async def fake_sources(topic, hypotheses, max_sources):
        return ["q1", "q2"], [
            {"id": "S1", "title": "A", "url": "https://a.example", "snippet": "a", "source_type": "web"},
            {"id": "S2", "title": "B", "url": "https://b.example", "snippet": "b", "source_type": "web"},
        ]

    captured = {}

    async def fake_completion(**kwargs):
        captured.update(kwargs)
        return '{"status":"partial","verification_summary":"部分确认","evidence_cards":[],"angles":[],"scripts":[{"version":"事实解释版","script":"现有公开信息尚不能完全确认。","supporting_sources":["S1","S2"]}]}'

    monkeypatch.setattr(fast_script_module, "collect_duckduckgo_sources", fake_sources)
    monkeypatch.setattr(fast_script_module, "create_chat_completion", fake_completion)
    cfg = SimpleNamespace(
        fast_llm_provider="openai",
        fast_llm_model="test-fast",
        fast_token_limit=6000,
        llm_kwargs={},
    )
    result = await generate_fast_scripts(
        {
            "topic": "topic",
            "hypotheses": [],
            "audience": "普通用户",
            "duration_seconds": 90,
            "script_count": 3,
            "max_sources": 10,
        },
        config=cfg,
    )

    assert result["metrics"]["llm_calls"] == 1
    assert result["status"] == "partial"
    assert captured["stream"] is True
    assert captured["model"] == "test-fast"
