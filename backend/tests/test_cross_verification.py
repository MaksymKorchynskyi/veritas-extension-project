"""Tests for claim cross-verification, the DuckDuckGo wrapper and domain reputation checks.

External effects are stubbed: the query/cross-reference agents via `run_agent`, the search
via `DDGS` or `search_duckduckgo`. AI is disabled by `conftest` unless a test patches
`ai_available`.
"""

import time
from typing import Any, ClassVar

import pytest
from ddgs.exceptions import RatelimitException

from app.models.schemas import (
    CrossReferenceResult,
    DomainReputationResult,
    GeminiHighlight,
    QueryGenerationResult,
    VerifiableClaim,
)
from app.services import cross_verification as cv
from app.services.cross_verification import Snippet
from app.services.domain_reputation import find_local_reputation

SNIPPETS: list[Snippet] = [
    {"body": "snippet one", "href": "https://first.example/a"},
    {"body": "snippet two", "href": "https://second.example/b"},
]


def _claim(paragraph_id: int = 1) -> VerifiableClaim:
    """Build a claim whose text is derived from its paragraph ID."""
    return VerifiableClaim(paragraph_id=paragraph_id, claim_text=f"claim {paragraph_id}")


def _stub_pipeline_steps(
    monkeypatch: pytest.MonkeyPatch,
    *,
    query: str = "search query",
    snippets: list[Snippet] | None = None,
    verdict: CrossReferenceResult | None = None,
) -> None:
    """Stub the three steps of `process_single_claim`: query, search and verdict.

    Args:
        monkeypatch: Pytest fixture used to patch `app.services.cross_verification`.
        query: Search query returned by the query agent; empty simulates a failure.
        snippets: Search results; `None` selects `SNIPPETS`.
        verdict: Verdict returned by the cross-reference agent.
    """

    async def run_query_agent(_: str) -> str:
        return query

    async def search_duckduckgo(_: str) -> list[Snippet]:
        return SNIPPETS if snippets is None else snippets

    async def run_cross_agent(_: str, __: list[Snippet]) -> CrossReferenceResult | None:
        return verdict

    monkeypatch.setattr(cv, "run_query_agent", run_query_agent)
    monkeypatch.setattr(cv, "search_duckduckgo", search_duckduckgo)
    monkeypatch.setattr(cv, "run_cross_agent", run_cross_agent)


async def test_single_claim_without_query_is_unverified(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_pipeline_steps(monkeypatch, query="")
    assert await cv.process_single_claim(_claim()) == ("UNVERIFIED", None, None)


async def test_single_claim_without_snippets_is_unverified(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_pipeline_steps(monkeypatch, snippets=[])
    assert await cv.process_single_claim(_claim()) == ("UNVERIFIED", None, None)


async def test_single_claim_without_verdict_is_unverified(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_pipeline_steps(monkeypatch, verdict=None)
    assert await cv.process_single_claim(_claim()) == ("UNVERIFIED", None, None)


async def test_confirmed_claim_keeps_evidence_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """The first search result's URL is reported as evidence."""
    verdict = CrossReferenceResult(status="CONFIRMED", reason="matches")
    _stub_pipeline_steps(monkeypatch, verdict=verdict)
    assert await cv.process_single_claim(_claim()) == ("CONFIRMED", None, "https://first.example/a")


async def test_contradicted_claim_produces_risk_highlight(monkeypatch: pytest.MonkeyPatch) -> None:
    verdict = CrossReferenceResult(status="CONTRADICTED", reason="numbers differ")
    _stub_pipeline_steps(monkeypatch, verdict=verdict)
    status, highlight, url = await cv.process_single_claim(_claim(7))
    assert status == "CONTRADICTED"
    assert url == "https://first.example/a"
    assert highlight is not None
    assert (highlight.paragraph_id, highlight.severity, highlight.reason) == (
        7,
        "risk",
        "numbers differ",
    )


async def test_unverified_verdict_drops_evidence_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """An UNVERIFIED verdict carries no evidence URL even though snippets were found."""
    verdict = CrossReferenceResult(status="UNVERIFIED", reason="irrelevant")
    _stub_pipeline_steps(monkeypatch, verdict=verdict)
    assert await cv.process_single_claim(_claim()) == ("UNVERIFIED", None, None)


async def test_verify_claims_with_no_claims() -> None:
    assert await cv.verify_claims([]) == ([], 0, 0, [])


async def test_verify_claims_aggregates_statuses_and_limits_to_five(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the first `MAX_CLAIMS_TO_VERIFY` claims are checked; counts and details match."""
    seen: list[int] = []
    statuses = {0: "CONFIRMED", 1: "CONTRADICTED", 2: "UNVERIFIED"}

    async def process_single_claim(claim: VerifiableClaim) -> tuple[str, Any, str | None]:
        seen.append(claim.paragraph_id)
        status = statuses.get(claim.paragraph_id, "UNVERIFIED")
        if status == "CONTRADICTED":
            highlight = GeminiHighlight(
                paragraph_id=claim.paragraph_id, severity="risk", category="c", reason="r"
            )
            return status, highlight, "https://e.example"
        return status, None, None

    monkeypatch.setattr(cv, "process_single_claim", process_single_claim)
    highlights, n_conf, n_contra, details = await cv.verify_claims([_claim(i) for i in range(8)])

    assert sorted(seen) == [0, 1, 2, 3, 4]
    assert (n_conf, n_contra, len(highlights), len(details)) == (1, 1, 1, 5)
    assert details[1] == {
        "paragraph_id": 1,
        "claim_text": "claim 1",
        "status": "CONTRADICTED",
        "evidence_url": "https://e.example",
    }


class FakeDDGS:
    """Stands in for `ddgs.DDGS`.

    Configured through class attributes because the code under test instantiates the class
    itself: `results` is returned by `text()`, `error` (if set) is raised instead, and
    `timeouts` records the HTTP timeout passed to each instance.
    """

    results: ClassVar[list[dict[str, str]]] = []
    error: Exception | None = None
    timeouts: ClassVar[list[float]] = []

    def __init__(self, timeout: float) -> None:
        FakeDDGS.timeouts.append(timeout)

    def text(self, query: str, max_results: int) -> list[dict[str, str]]:
        assert max_results == cv.MAX_SEARCH_RESULTS
        if FakeDDGS.error:
            raise FakeDDGS.error
        return FakeDDGS.results


def test_duckduckgo_results_are_normalised(monkeypatch: pytest.MonkeyPatch) -> None:
    """Results without a body are dropped, extra keys removed and a missing href defaults to ""."""
    monkeypatch.setattr(cv, "DDGS", FakeDDGS)
    FakeDDGS.error = None
    FakeDDGS.results = [
        {"body": "b", "href": "h", "title": "ignored"},
        {"title": "no body"},
        {"body": "only body"},
    ]
    assert cv._do_duckduckgo_search("q") == [
        {"body": "b", "href": "h"},
        {"body": "only body", "href": ""},
    ]
    assert FakeDDGS.timeouts[-1] == cv.DDGS_HTTP_TIMEOUT_S


@pytest.mark.parametrize("error", [RatelimitException("slow down"), RuntimeError("boom")])
def test_duckduckgo_errors_yield_no_results(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    monkeypatch.setattr(cv, "DDGS", FakeDDGS)
    FakeDDGS.error = error
    assert cv._do_duckduckgo_search("q") == []


async def test_search_skips_empty_query() -> None:
    assert await cv.search_duckduckgo("") == []


def _slow_search(_: str) -> list[Snippet]:
    """Blocking search that outlives the patched `SEARCH_TIMEOUT_S`."""
    time.sleep(0.2)
    return SNIPPETS


async def test_search_times_out_gracefully(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cv, "SEARCH_TIMEOUT_S", 0.01)
    monkeypatch.setattr(cv, "_do_duckduckgo_search", _slow_search)
    assert await cv.search_duckduckgo("q") == []


async def test_search_returns_results(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cv, "_do_duckduckgo_search", lambda _: SNIPPETS)
    assert await cv.search_duckduckgo("q") == SNIPPETS


class AgentRecorder:
    """Replaces `run_agent`, returns a fixed result and records the prompts it received."""

    def __init__(self, result: Any) -> None:
        self.result = result
        self.prompts: list[str] = []
        self.kwargs: list[dict[str, Any]] = []

    async def __call__(self, prompt: str, system: str, schema: type, **kwargs: Any) -> Any:
        self.prompts.append(prompt)
        self.kwargs.append(kwargs)
        return self.result


async def test_query_agent_returns_query_or_empty_string(monkeypatch: pytest.MonkeyPatch) -> None:
    recorder = AgentRecorder(QueryGenerationResult(english_query="kyiv rada law"))
    monkeypatch.setattr(cv, "run_agent", recorder)
    assert await cv.run_query_agent("some claim") == "kyiv rada law"
    assert recorder.prompts == ["ORIGINAL CLAIM: some claim"]
    assert recorder.kwargs[0]["max_retries"] == cv.AGENT_MAX_RETRIES

    monkeypatch.setattr(cv, "run_agent", AgentRecorder(None))
    assert await cv.run_query_agent("some claim") == ""


async def test_cross_agent_needs_ai_and_snippets(monkeypatch: pytest.MonkeyPatch) -> None:
    """The agent is skipped without AI or snippets; otherwise snippets are listed in the prompt."""
    recorder = AgentRecorder(CrossReferenceResult(status="CONFIRMED", reason="r"))
    monkeypatch.setattr(cv, "run_agent", recorder)
    assert await cv.run_cross_agent("claim", SNIPPETS) is None  # AI is disabled by conftest
    monkeypatch.setattr(cv, "ai_available", lambda: True)
    assert await cv.run_cross_agent("claim", []) is None
    assert recorder.prompts == []

    result = await cv.run_cross_agent("claim", SNIPPETS)
    assert result is not None
    assert recorder.prompts == [
        "ORIGINAL CLAIM: claim\n\nSEARCH RESULTS (SNIPPETS):\n- snippet one\n- snippet two"
    ]


async def test_reputation_empty_domain() -> None:
    result = await cv.check_domain_reputation("")
    assert result.trust_index == 0.5


@pytest.mark.parametrize("domain", ["bbc.com", "www.bbc.com", "m.bbc.com"])
async def test_reputation_uses_local_table_including_subdomains(domain: str) -> None:
    expected = find_local_reputation("bbc.com")
    assert expected is not None
    result = await cv.check_domain_reputation(domain)
    assert result.trust_index == expected["trust_index"]


async def test_reputation_without_ai_is_neutral() -> None:
    result = await cv.check_domain_reputation("unknown-site.example")
    assert result.trust_index == 0.5
    assert "AI offline" in result.background_summary


async def test_reputation_without_search_results_is_neutral(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(cv, "ai_available", lambda: True)

    async def no_results(_: str) -> list[Snippet]:
        return []

    monkeypatch.setattr(cv, "search_duckduckgo", no_results)
    result = await cv.check_domain_reputation("unknown-site.example")
    assert result.trust_index == 0.5


async def test_reputation_prompt_contains_snippet_text_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only snippet bodies reach the prompt; result URLs are left out."""
    monkeypatch.setattr(cv, "ai_available", lambda: True)
    recorder = AgentRecorder(DomainReputationResult(trust_index=0.2, background_summary="doubtful"))
    monkeypatch.setattr(cv, "run_agent", recorder)

    async def results(_: str) -> list[Snippet]:
        return SNIPPETS

    monkeypatch.setattr(cv, "search_duckduckgo", results)
    result = await cv.check_domain_reputation("unknown-site.example")

    assert result.trust_index == 0.2
    assert recorder.prompts == [
        "TARGET DOMAIN: unknown-site.example\n\nREPUTATION SNIPPETS:\n- snippet one\n- snippet two"
    ]


async def test_reputation_agent_failure_falls_back_to_neutral(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(cv, "ai_available", lambda: True)
    monkeypatch.setattr(cv, "run_agent", AgentRecorder(None))

    async def results(_: str) -> list[Snippet]:
        return SNIPPETS

    monkeypatch.setattr(cv, "search_duckduckgo", results)
    result = await cv.check_domain_reputation("unknown-site.example")
    assert result.trust_index == 0.5
