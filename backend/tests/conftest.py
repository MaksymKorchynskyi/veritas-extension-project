"""Shared pytest fixtures for the backend test suite.

Every test runs with the Gemini client disabled (see `_no_ai`), so the suite never reaches
the network and does not need a `GEMINI_API_KEY`. Tests that need an AI response install
their own stubs with `monkeypatch`.
"""

from collections.abc import Iterator

import pytest

from app.models.schemas import AnalysisRequest, ParagraphModel
from app.services.llm import base_agent


@pytest.fixture(autouse=True)
def _no_ai(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Disable the real Gemini client regardless of the developer's `.env` file.

    Patching the module attribute, rather than the environment, also bypasses the
    `functools.cache` on `get_client`, so `ai_available()` and `run_agent()` behave as
    if no API key were configured.
    """
    monkeypatch.setattr(base_agent, "get_client", lambda: None)
    yield


@pytest.fixture
def article_request() -> AnalysisRequest:
    """Return a small, valid English analysis request with three paragraphs.

    The paragraphs contain 7, 4 and 9 words respectively (20 in total), which the pipeline
    tests rely on when checking the word count passed to the objectivity score.
    """
    return AnalysisRequest(
        url="https://www.example-news.com/a/1",
        title="Headline",
        html_content="<p>x</p>",
        language="en",
        paragraphs=[
            ParagraphModel(id=1, text="First paragraph has seven words here ok."),
            ParagraphModel(id=2, text="Second one is shorter."),
            ParagraphModel(id=3, text="Third paragraph with a few more words to count."),
        ],
    )
