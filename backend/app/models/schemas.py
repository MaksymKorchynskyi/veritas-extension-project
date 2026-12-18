"""Pydantic schemas: the API request and response, and structured LLM-agent outputs.

The module has two groups of models:

* **Agent outputs** (`VerifiableClaim` ... `DomainReputationResult`) are passed to Gemini
  as response schemas by `app.services.llm.base_agent.run_agent`. Their class docstrings
  and field descriptions are part of the JSON schema the model reads, so they are written
  as short instructions to the model. Put developer notes in comments, not docstrings.
* **API models** (`ParagraphModel` ... `AnalysisResponse`) define the HTTP contract with
  the browser extension and appear in the OpenAPI document.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field

# Request size limits that reject oversized payloads before any processing starts.
MAX_PARAGRAPHS = 2000
MAX_PARAGRAPH_CHARS = 100_000
MAX_HTML_CHARS = 10_000_000


# ---------------------------------------------------------------------------------------
# Structured outputs of the LLM agents (visible to the model, see the module docstring).
# ---------------------------------------------------------------------------------------


class VerifiableClaim(BaseModel):
    """A verifiable factual claim extracted from the article."""

    paragraph_id: int = Field(..., description="The ID of the paragraph where the claim is located")
    claim_text: str = Field(
        ..., description="The exact factual claim (dates, statistics, quotes, actions)"
    )


class FactExtraction(BaseModel):
    """Output of the factual claim extraction agent."""

    verifiable_claims: list[VerifiableClaim] = Field(
        default_factory=list,
        description="Max 5 hard, concrete claims extracted from the article",
    )
    raw_thoughts: str | None = Field(default=None, description="Chain-of-thought reasoning")


class GeminiHighlight(BaseModel):
    """A problematic text segment identified by an AI agent."""

    paragraph_id: int = Field(..., description="The exact paragraph ID (from [ID: X] markers)")
    severity: Literal["warning", "risk"] = Field(
        ...,
        description="warning=bias/unverified, risk=manipulation/fake",
    )
    category: str = Field(..., description="Short label in article's language (2-4 words)")
    reason: str = Field(..., description="1-2 sentence explanation in article's language")


# The pipeline and its logs refer to this agent as the "Judge"; its counts feed the BRS
# formulas in app.services.scoring.
class JudgeEvaluation(BaseModel):
    """Output of the ArticleMetricsExtractor: inputs for the BRS formulas."""

    citations_count: int = Field(..., ge=0, description="Number of verifiable named citations")
    emotional_words_count: int = Field(
        ..., ge=0, description="Number of manipulative/emotional phrases"
    )
    found_citations: list[str] = Field(
        default_factory=list,
        description="Exact text snippets of each identified citation (e.g. 'Minister X stated...')",
    )
    found_emotional_words: list[str] = Field(
        default_factory=list,
        description="Exact manipulative/emotional words or phrases found",
    )
    highlights: list[GeminiHighlight] = Field(
        default_factory=list,
        description="0-3 problematic text segments",
    )
    explainer: str = Field(..., description="2-4 sentence editorial summary in target language")
    raw_thoughts: str | None = Field(default=None, description="Chain-of-thought reasoning")


class QueryGenerationResult(BaseModel):
    """Output of the search query generator."""

    english_query: str = Field(
        ..., description="Short search query (3-7 keywords in the claim's language)"
    )


class CrossReferenceResult(BaseModel):
    """Output of the cross-verification agent (CrossReferenceAgent)."""

    status: Literal["CONFIRMED", "CONTRADICTED", "UNVERIFIED"] = Field(
        ..., description="Verdict based on search snippets vs original claim"
    )
    reason: str = Field(
        ..., description="Short explanation in the language of the original article"
    )


# Also built directly from the local reputation table and for neutral fallbacks.
class DomainReputationResult(BaseModel):
    """Output of the domain reputation agent (ReputationAgent)."""

    trust_index: float = Field(..., description="0.0 to 1.0 trust index for the domain")
    background_summary: str = Field(..., description="Short description of the domain's reputation")


# ---------------------------------------------------------------------------------------
# HTTP API contract with the browser extension.
# ---------------------------------------------------------------------------------------


class ParagraphModel(BaseModel):
    """A single article paragraph extracted on the client by Readability.js."""

    id: int = Field(..., description="Unique index of the paragraph")
    text: str = Field(
        ..., max_length=MAX_PARAGRAPH_CHARS, description="Text content of the paragraph"
    )


class AnalysisRequest(BaseModel):
    """Analysis request: the article as parsed by the browser extension.

    Paragraph IDs are echoed back in highlights and claims, so the extension can map
    findings to the paragraphs on the page.
    """

    url: str = Field(..., max_length=2048, description="URL of the article")
    title: str = Field(..., max_length=2000, description="Article title from Readability.js")
    html_content: str = Field(
        ..., max_length=MAX_HTML_CHARS, description="Clean article HTML (for link extraction)"
    )
    paragraphs: list[ParagraphModel] = Field(
        ..., max_length=MAX_PARAGRAPHS, description="Indexed paragraphs"
    )
    language: str = Field(default="uk", description="Target response language (uk/en)")


class CriteriaScore(BaseModel):
    """Per-criterion scores (0-100), each computed with the Beta Reputation System."""

    credibility: float = Field(
        ..., ge=0, le=100, description="Cross-verification-based credibility (BRS)"
    )
    transparency: float = Field(..., ge=0, le=100, description="Citation-based transparency (BRS)")
    objectivity: float = Field(
        ..., ge=0, le=100, description="Emotional analysis objectivity (BRS)"
    )


class ScoringInputs(BaseModel):
    """Raw inputs of the BRS formulas.

    Returned to the extension, which uses them to visualize how each score was computed.
    """

    n_confirmed: int = Field(default=0, description="Cross-verified confirmed claims count")
    n_contradicted: int = Field(default=0, description="Cross-verified contradicted claims count")
    n_unverified: int = Field(default=0, description="Unverified claims count")
    domain_trust: float = Field(default=0.5, description="Domain reputation base rate (0.0-1.0)")
    citations_count: int = Field(
        default=0, description="Named citations found by ArticleMetricsExtractor"
    )
    emotional_words_count: int = Field(
        default=0, description="Manipulative phrases found by ArticleMetricsExtractor"
    )
    total_words: int = Field(default=0, description="Total word count of article text")
    found_citations: list[str] = Field(
        default_factory=list, description="Exact citation text snippets"
    )
    found_emotional_words: list[str] = Field(
        default_factory=list, description="Exact emotional/manipulative phrases"
    )


class ExtractedClaimResult(BaseModel):
    """A claim extracted from the article together with its cross-verification verdict."""

    paragraph_id: int = Field(..., description="Source paragraph ID")
    claim_text: str = Field(..., description="The extracted factual claim")
    status: str = Field(default="UNVERIFIED", description="CONFIRMED / CONTRADICTED / UNVERIFIED")
    evidence_url: str | None = Field(
        default=None, description="URL of the evidence found during cross-verification"
    )


class Highlight(BaseModel):
    """A paragraph-level finding that the extension highlights on the web page."""

    paragraph_id: int = Field(..., description="ID of the paragraph to highlight")
    severity: Literal["warning", "risk"] = Field(..., description="Severity level")
    category: str = Field(default="", description="Short label")
    reason: str = Field(default="", description="Detailed explanation")


class AnalysisResponse(BaseModel):
    """Analysis result: the trust score with its breakdown and supporting evidence.

    `scoring_inputs` is None in the neutral fallback response returned when the analysis
    could not be completed; such responses are not cached.
    """

    trust_score: float = Field(..., ge=0, le=100, description="Final BRS-weighted trust score")
    criteria: CriteriaScore = Field(..., description="Individual criterion scores")
    explainer: str = Field(default="", description="Human-readable analysis summary")
    highlights: list[Highlight] = Field(
        default_factory=list, description="Problematic text segments"
    )
    scoring_inputs: ScoringInputs | None = Field(
        default=None, description="Raw inputs used in BRS formulas"
    )
    extracted_claims: list[ExtractedClaimResult] = Field(
        default_factory=list, description="Claims extracted and verified"
    )
    ml_metrics: dict[str, Any] = Field(
        default_factory=dict, description="Reserved for future ML metrics"
    )
