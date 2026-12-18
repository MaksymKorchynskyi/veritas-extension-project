"""Tests for the request side of the benchmark helpers in `benchmark_common`.

The API is replaced by an `httpx.MockTransport`, so no server is needed.
"""

import httpx

from tests.benchmark_common import Article, analyze_one

ARTICLE: Article = {
    "id": "A1",
    "category": "A",
    "expected": (60, 100),
    "title": "A headline",
    "url": "https://www.example.com/news/1",
    "paragraphs": ["First paragraph.", "Second paragraph."],
}

RESPONSE = {
    "trust_score": 72.0,
    "criteria": {"credibility": 70.0, "transparency": 60.0, "objectivity": 80.0},
    "highlights": [],
    "explainer": "Summary.",
}


def _client(seen: list[httpx.Request]) -> httpx.AsyncClient:
    """Return a client whose transport records every request and answers with RESPONSE."""

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=RESPONSE)

    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


async def test_analyze_one_uses_the_cache_by_default() -> None:
    seen: list[httpx.Request] = []
    async with _client(seen) as client:
        result = await analyze_one(client, ARTICLE)
    assert result["status"] == "OK"
    assert "cache-control" not in seen[0].headers


async def test_analyze_one_can_bypass_the_cache() -> None:
    """`bypass_cache=True` asks the server for a fresh analysis (used by the stability test)."""
    seen: list[httpx.Request] = []
    async with _client(seen) as client:
        result = await analyze_one(client, ARTICLE, bypass_cache=True)
    assert result["status"] == "OK"
    assert seen[0].headers["cache-control"] == "no-cache"
