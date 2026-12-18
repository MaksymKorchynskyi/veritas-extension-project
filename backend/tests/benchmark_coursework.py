"""Benchmark VERITAS on the curated coursework dataset (48 articles, 16 per category).

The articles come from `benchmark_articles_coursework.py`. Results are saved to
`tests/results/coursework_results.json` and `coursework_results.csv` (plus a timestamped
copy), which can be loaded into `test_dashboard.html`.

Usage (from the `backend` directory, with the API server running and configured with a
`GEMINI_API_KEY`)::

    python -m tests.benchmark_coursework
"""

import asyncio
import logging
from datetime import datetime

from tests.benchmark_articles_coursework import COURSEWORK_ARTICLES
from tests.benchmark_common import (
    RULE,
    backend_is_healthy,
    configure_logging,
    log_summary,
    run_articles,
    save_results,
)

logger = logging.getLogger(__name__)


async def main() -> None:
    """Run the coursework benchmark, log a summary and save the results."""
    configure_logging()
    logger.info("\n%s", RULE)
    logger.info("  VERITAS COURSEWORK BENCHMARK - %s", datetime.now().strftime("%Y-%m-%d %H:%M"))
    logger.info("  Articles: %d (16xA + 16xB + 16xC)", len(COURSEWORK_ARTICLES))
    logger.info(RULE)

    if not await backend_is_healthy():
        return

    results = await run_articles(COURSEWORK_ARTICLES)
    log_summary("COURSEWORK BENCHMARK SUMMARY", results)

    save_results(
        results,
        timestamped_csv_prefix="coursework",
        json_name="coursework_results.json",
        latest_csv_name="coursework_results.csv",
    )

    logger.info("\n%s", RULE)
    logger.info("  Coursework benchmark complete!")
    logger.info("%s\n", RULE)


if __name__ == "__main__":
    asyncio.run(main())
