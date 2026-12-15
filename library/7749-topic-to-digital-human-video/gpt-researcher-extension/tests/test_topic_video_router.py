import pytest

import backend.server.topic_video_router as router_module
from backend.server.topic_video_router import DuckDuckGoSearchRequest, search_duckduckgo


@pytest.mark.asyncio
async def test_duckduckgo_route_normalizes_results(monkeypatch):
    class FakeDuckduckgo:
        def __init__(self, query):
            assert query == "test topic"

        def search(self, max_results):
            assert max_results == 2
            return [
                {
                    "title": "Example",
                    "href": "https://example.com/story",
                    "body": "Evidence snippet",
                }
            ]

    monkeypatch.setattr(router_module, "Duckduckgo", FakeDuckduckgo)
    response = await search_duckduckgo(
        DuckDuckGoSearchRequest(query="test topic", max_results=2)
    )

    assert response["provider"] == "duckduckgo"
    assert response["results"][0]["url"] == "https://example.com/story"
