"""Article analysis route (`POST /analyze`)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from app.models.schemas import AnalysisRequest, AnalysisResponse
from app.services.cache import AnalysisCache
from app.services.pipeline import process_article
from app.utils import get_domain

router = APIRouter()

# Accepted length of the article text (all paragraphs joined), in characters. Shorter
# input is not a meaningful article; longer input would inflate LLM prompts and cost.
MIN_TEXT_CHARS = 50
MAX_TEXT_CHARS = 200_000


def get_cache(request: Request) -> AnalysisCache:
    """Return the application-wide analysis cache (FastAPI dependency)."""
    cache: AnalysisCache = request.app.state.analysis_cache
    return cache


def bypasses_cache(cache_control: str | None) -> bool:
    """Return True if a `Cache-Control` request header carries the `no-cache` directive.

    Per RFC 9111, `no-cache` asks the server not to reuse a stored response, so the
    article is analyzed again. Directive names are case-insensitive; arguments such as
    `max-age=0` are ignored.

    Args:
        cache_control: Raw value of the `Cache-Control` request header, if any.

    Returns:
        Whether the cached analysis must be skipped.
    """
    if not cache_control:
        return False
    directives = {part.split("=", 1)[0].strip().lower() for part in cache_control.split(",")}
    return "no-cache" in directives


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_article(
    request: AnalysisRequest,
    cache: Annotated[AnalysisCache, Depends(get_cache)],
    cache_control: Annotated[str | None, Header()] = None,
) -> AnalysisResponse:
    """Analyze the credibility of a news article.

    The browser extension sends the article as indexed paragraphs. A recent analysis of
    the same article is served from the in-memory cache; otherwise the full VERITAS
    pipeline runs: claim extraction, web cross-verification, domain reputation, article
    metrics and Beta Reputation System scoring. Send `Cache-Control: no-cache` to force a
    fresh analysis; its result replaces the cached one.

    Responds with `400 Bad Request` when the article has no paragraphs, its text is
    shorter than 50 or longer than 200,000 characters, or the headline is empty.
    """
    headline = request.title.strip()

    if not request.paragraphs:
        raise HTTPException(status_code=400, detail="Article text too short (no paragraphs found)")

    full_text = " ".join(p.text for p in request.paragraphs)

    if len(full_text) < MIN_TEXT_CHARS:
        raise HTTPException(
            status_code=400, detail="Article text too short (minimum 50 characters)"
        )

    if len(full_text) > MAX_TEXT_CHARS:
        raise HTTPException(
            status_code=400, detail="Article text too long (maximum 200000 characters)"
        )

    if not headline:
        raise HTTPException(status_code=400, detail="Headline is required")

    article_domain = get_domain(request.url)

    cache_key = cache.make_key(article_domain, headline, request.language, full_text)
    if not bypasses_cache(cache_control):
        cached_response = cache.get(cache_key)
        if cached_response is not None:
            return cached_response

    response = await process_article(request)

    # Degraded fallback responses carry no scoring_inputs. Do not cache them, so that the
    # next request for the same article retries the full analysis.
    if response.scoring_inputs is not None:
        cache.set(cache_key, response)

    return response
