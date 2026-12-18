"""Mathematical scoring of VERITAS.

All formulas are based on a single source:

    Jøsang, A. & Ismail, R. (2002).
    "The Beta Reputation System."
    Proceedings of the 15th Bled Electronic Commerce Conference, pp. 324-337.

Core BRS formula (Equation 3)::

    E(p) = (r + W · a) / (r + s + W)

Where:
    r  - amount of positive evidence (weighted)
    s  - amount of negative evidence (weighted)
    W  - weight of the prior (2 by default, the non-informative Bayesian prior)
    a  - base rate (prior probability, domain-specific)

Evidence weights for credibility (see `calculate_credibility`):
    - claim confirmed by cross-verification:      weight 1.0 (r)
    - claim contradicted by cross-verification:   weight 1.0 (s)
    - named citation in the article text:         weight 0.2 (r)
    - emotional or manipulative phrase:           weight 0.3 (s)
    - concrete claim that could not be verified:  weight 0.4 (s)

Transparency and objectivity use the same formula with their own evidence. All scores
are on a 0-100 scale. `veritas-landing/src/lib/scoring.ts` is a TypeScript port of this
module and must be kept in sync with it.
"""


def _brs_expected(r: float, s: float, a: float = 0.5, prior_weight: float = 2.0) -> float:
    """Return the expected trust of the Jøsang Beta Reputation System.

    E(p) = (r + W * a) / (r + s + W)

    With W=2 and a=0.5 this equals the expected value of the Beta(α, β)
    distribution: E = α / (α + β), where α=r+1 and β=s+1.

    Args:
        r: Positive evidence.
        s: Negative evidence.
        a: Base rate (prior probability of trust), in [0, 1].
        prior_weight: Weight W of the prior.

    Returns:
        Expected trust in [0, 1].
    """
    return (r + prior_weight * a) / (r + s + prior_weight)


def calculate_credibility(
    n_conf: int,
    n_contra: int,
    domain_trust: float = 0.5,
    citations_count: int = 0,
    emotional_words_count: int = 0,
    n_unverified: int = 0,
) -> float:
    """Compute credibility with the BRS by fusing evidence from several sources.

    Evidence sources (weighted as in BRS, Section 4):
        r = n_conf * 1.0  +  citations_count * 0.2
        s = n_contra * 1.0  +  emotional_words_count * 0.3  +  n_unverified * 0.4
        a = domain_trust (base rate from the domain reputation)

    This keeps credibility informative even when cross-verification is unavailable:

    - quality article (5 citations, 0 emotional phrases): credibility ≈ 67%;
    - propaganda (0 citations, 6 emotional phrases):      credibility ≈ 26%;
    - unverified concrete claims (n_unverified) lower credibility.

    Args:
        n_conf: Number of claims confirmed by cross-verification.
        n_contra: Number of claims contradicted by cross-verification.
        domain_trust: Domain reputation in [0, 1], used as the base rate.
        citations_count: Number of named citations in the article.
        emotional_words_count: Number of emotional or manipulative phrases.
        n_unverified: Number of checked claims that were neither confirmed nor
            contradicted.

    Returns:
        Credibility on a 0-100 scale.

    References:
        Jøsang & Ismail (2002), Eq. 3 and Section 4.
    """
    r = n_conf + citations_count * 0.2
    s = n_contra + emotional_words_count * 0.3 + n_unverified * 0.4

    score = _brs_expected(r=r, s=s, a=domain_trust) * 100.0
    return max(0.0, min(100.0, score))


def calculate_transparency(citations_count: int) -> float:
    """Compute transparency with the BRS under a conservative prior.

    Every named source or citation is positive evidence (r); there is no negative
    evidence (s=0). The base rate a=0.3 means an article has to *earn* transparency
    through citations: without any, it scores 30.

    Args:
        citations_count: Number of named citations in the article.

    Returns:
        Transparency on a 0-100 scale.

    References:
        Jøsang & Ismail (2002), Eq. 3.
    """
    score = _brs_expected(r=citations_count, s=0, a=0.3) * 100.0
    return max(0.0, min(100.0, score))


def calculate_objectivity(emotional_words_count: int, total_words: int) -> float:
    """Compute objectivity with the BRS over a dynamic observation window.

    The metrics agent counts manipulative phrases in the article. The article is
    modelled as K independent observations (`window`), where K grows with its length:
    one observation per 50 words, at least 8. Every emotional phrase is negative
    evidence (s, capped at K) and the remaining slots are positive evidence (r = K - s).
    The base rate is non-informative (a=0.5).

    Args:
        emotional_words_count: Number of emotional or manipulative phrases.
        total_words: Number of words in the article.

    Returns:
        Objectivity on a 0-100 scale.

    References:
        Jøsang & Ismail (2002), Eq. 3.
    """
    window = max(8, total_words // 50)
    s = min(emotional_words_count, window)
    r = window - s
    score = _brs_expected(r=r, s=s, a=0.5) * 100.0
    return max(0.0, min(100.0, score))


def aggregate_trust_score(credibility: float, transparency: float, objectivity: float) -> float:
    """Combine the criteria into the final trust score by simple additive weighting (SAW).

    Weights: credibility 50%, transparency 30%, objectivity 20%.

    Credibility below 50 (under the non-informative prior) means the evidence is net
    negative. The weighted sum is then multiplied by the discount
    `0.5 + credibility / 100`: when the factual basis is weak, the other criteria
    should matter less. This is a VERITAS heuristic, conceptually close to trust
    transitivity in Jøsang & Ismail (2002).

    Args:
        credibility: Credibility score, 0-100.
        transparency: Transparency score, 0-100.
        objectivity: Objectivity score, 0-100.

    Returns:
        Trust score on a 0-100 scale, rounded to one decimal place.
    """
    trust = 0.50 * credibility + 0.30 * transparency + 0.20 * objectivity

    if credibility < 50.0:
        discount = 0.5 + (credibility / 100.0)
        trust *= discount

    return max(0.0, min(100.0, round(trust, 1)))
