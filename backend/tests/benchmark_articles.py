"""Benchmark the VERITAS algorithm on a 50-article sample of the ISOT Fake News dataset.

Dataset: Ahmed et al. (2018),
https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset
(sampled into `benchmark_articles_isot.py` by `build_dataset_from_isot.py`).

Categories and expected Trust Score ranges:
  A - quality journalism (Reuters)          expected: 60-100
  B - biased / low quality                  expected: 25-60
  C - manipulative / fake                   expected: 0-30

After the main run, the first article is sent again `STABILITY_RUNS` times and the spread
of its score is reported. Results are saved to `tests/results/latest_results.{csv,json}`
plus a timestamped CSV.

Usage (from the `backend` directory, with the API server running and configured with a
`GEMINI_API_KEY`)::

    python -m tests.benchmark_articles
"""

import asyncio
import logging
import statistics
from datetime import datetime
from typing import Any

import httpx

from tests.benchmark_articles_isot import ARTICLES
from tests.benchmark_common import (
    RULE,
    Article,
    analyze_one,
    backend_is_healthy,
    configure_logging,
    log_summary,
    run_articles,
    save_results,
)

logger = logging.getLogger(__name__)

# Stability test: repeat one article and flag it as unstable if the score's standard
# deviation reaches STABILITY_MAX_STD points.
STABILITY_RUNS = 3
STABILITY_DELAY_S = 2
STABILITY_MAX_STD = 8


async def run_stability_test(
    client: httpx.AsyncClient, article: Article, runs: int = STABILITY_RUNS
) -> dict[str, Any]:
    """Analyze one article several times and report the spread of its Trust Score.

    Every request bypasses the server's analysis cache (`Cache-Control: no-cache`);
    otherwise the repeats of an article analyzed earlier in the run would be served from
    the cache and the deviation would always be 0.

    Args:
        client: Shared HTTP client.
        article: Article to analyze repeatedly.
        runs: Number of requests to send.

    Returns:
        The scores with their mean and standard deviation, or `std="N/A"` when fewer than
        two requests succeeded.
    """
    scores: list[float] = []
    for _ in range(runs):
        result = await analyze_one(client, article, bypass_cache=True)
        if result.get("status") == "OK":
            scores.append(result["trust_score"])
        await asyncio.sleep(STABILITY_DELAY_S)

    if len(scores) < 2:
        return {"id": article["id"], "runs": len(scores), "std": "N/A"}

    std = statistics.stdev(scores)
    return {
        "id": article["id"],
        "runs": len(scores),
        "scores": scores,
        "mean": round(statistics.mean(scores), 1),
        "std": round(std, 1),
        "stable": "stable" if std < STABILITY_MAX_STD else "unstable",
    }


async def main() -> None:
    """Run the benchmark and the stability test, then save the results."""
    configure_logging()
    logger.info("\n%s", RULE)
    logger.info(
        "  VERITAS ALGORITHM BENCHMARK (ISOT) - %s", datetime.now().strftime("%Y-%m-%d %H:%M")
    )
    logger.info("  Articles: %d", len(ARTICLES))
    logger.info(RULE)

    if not await backend_is_healthy():
        return

    results = await run_articles(ARTICLES)
    log_summary("BENCHMARK SUMMARY", results)

    logger.info("\n%s", "-" * 65)
    logger.info("  STABILITY TEST (running %s x%d)...", ARTICLES[0]["id"], STABILITY_RUNS)
    async with httpx.AsyncClient() as client:
        stability = await run_stability_test(client, ARTICLES[0])
    if stability.get("std") != "N/A":
        logger.info("    Scores: %s", stability["scores"])
        logger.info(
            "    Mean: %s, Std Dev: %s (%s)",
            stability["mean"],
            stability["std"],
            stability["stable"],
        )
    else:
        logger.info("    Could not complete stability test")

    save_results(
        results,
        timestamped_csv_prefix="benchmark",
        json_name="latest_results.json",
        latest_csv_name="latest_results.csv",
    )

    logger.info("\n%s", RULE)
    logger.info("  Benchmark complete!")
    logger.info("%s\n", RULE)


if __name__ == "__main__":
    asyncio.run(main())
