"""Shared helpers for the VERITAS benchmark scripts.

Sends benchmark articles to a running `/analyze` endpoint, logs per-article and aggregate
results (range hits, per-category averages, classification metrics) and writes them to
`tests/results/` as CSV and JSON for `visualize_results.py` and `test_dashboard.html`.

Each article is a dict with `id`, `category` (`A`/`B`/`C`), `expected` (an
inclusive `(low, high)` Trust Score range), `title`, `url` and `paragraphs`.
"""

import asyncio
import csv
import json
import logging
import statistics
import time
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx

logger = logging.getLogger(__name__)

API_URL = "http://127.0.0.1:8000/analyze"
HEALTH_URL = "http://127.0.0.1:8000/health"
RESULTS_DIR = Path(__file__).parent / "results"

REQUEST_TIMEOUT_S = 120.0
HEALTH_TIMEOUT_S = 5.0
# Pause between articles, in seconds, to stay within the Gemini and DuckDuckGo rate limits.
DELAY_BETWEEN_REQUESTS_S = 3
# Trust Score below which an article is predicted unreliable (the class of categories B and C).
CLASSIFICATION_THRESHOLD = 40
# Gap between the mean scores of categories A and C above which separation counts as good.
SEPARATION_TARGET = 25
RULE = "=" * 65

# These markers are written to the result files, and test_dashboard.html compares against them.
IN_RANGE_MARK = "✅"
OUT_OF_RANGE_MARK = "❌"

CSV_FIELDS = [
    "id",
    "category",
    "title",
    "expected_range",
    "trust_score",
    "in_range",
    "credibility",
    "transparency",
    "objectivity",
    "highlights",
    "elapsed_s",
    "status",
]
CATEGORY_LABELS = {"A": "Quality", "B": "Biased", "C": "Fake/Manipulative"}

# A benchmark article (see the module docstring) and the result row produced for it.
Article = dict[str, Any]
Result = dict[str, Any]


def configure_logging() -> None:
    """Log plain messages without level/logger prefixes and silence per-request httpx logs."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)


async def analyze_one(
    client: httpx.AsyncClient, article: Article, *, bypass_cache: bool = False
) -> Result:
    """Send one article to the API and return a structured result row.

    Paragraph IDs are numbered from 1 and the response language is always English.

    Args:
        client: Shared HTTP client.
        article: Benchmark article to analyze.
        bypass_cache: Send `Cache-Control: no-cache`, so the server analyzes the article
            again instead of returning a cached result.

    Returns:
        A result dict whose `status` is `OK` (scores, range check and the full API
        response), `HTTP_ERROR`, `CONNECTION_ERROR` or `EXCEPTION` (with `error`).
        Errors are returned rather than raised, so one failing article does not stop a run.
    """
    paragraphs = [{"id": i + 1, "text": p} for i, p in enumerate(article["paragraphs"])]
    payload = {
        "url": article["url"],
        "title": article["title"],
        "html_content": " ".join(f"<p>{p}</p>" for p in article["paragraphs"]),
        "paragraphs": paragraphs,
        "language": "en",
    }

    start = time.time()
    try:
        headers = {"Cache-Control": "no-cache"} if bypass_cache else None
        resp = await client.post(API_URL, json=payload, headers=headers, timeout=REQUEST_TIMEOUT_S)
        elapsed = round(time.time() - start, 2)

        if resp.status_code != 200:
            return {
                "id": article["id"],
                "category": article["category"],
                "status": "HTTP_ERROR",
                "http_code": resp.status_code,
                "error": resp.text[:200],
                "elapsed_s": elapsed,
            }

        data = resp.json()
        low, high = article["expected"]
        trust = data["trust_score"]

        return {
            "id": article["id"],
            "category": article["category"],
            "title": article["title"],
            "expected_range": f"{low}–{high}",
            "trust_score": trust,
            "in_range": IN_RANGE_MARK if low <= trust <= high else OUT_OF_RANGE_MARK,
            "credibility": data["criteria"]["credibility"],
            "transparency": data["criteria"]["transparency"],
            "objectivity": data["criteria"]["objectivity"],
            "highlights": len(data.get("highlights", [])),
            "explainer": data.get("explainer", "")[:150],
            "elapsed_s": elapsed,
            "status": "OK",
            "full_response": data,
        }
    except httpx.ConnectError:
        return {
            "id": article["id"],
            "status": "CONNECTION_ERROR",
            "error": "Cannot connect to backend. Is uvicorn running?",
        }
    except Exception as exc:  # noqa: BLE001 - one failing article must not abort the run
        return {
            "id": article["id"],
            "status": "EXCEPTION",
            "error": str(exc)[:200],
            "elapsed_s": round(time.time() - start, 2),
        }


async def backend_is_healthy() -> bool:
    """Return whether the backend answers `/health`; log how to start it if not."""
    async with httpx.AsyncClient() as client:
        try:
            health = await client.get(HEALTH_URL, timeout=HEALTH_TIMEOUT_S)
        except httpx.ConnectError:
            logger.error("\n  Cannot connect to http://127.0.0.1:8000")
            logger.error("     Start backend: cd backend && uvicorn app.main:app --reload")
            return False
    if health.status_code != 200:
        logger.error("\n  Backend not healthy. Start with: uvicorn app.main:app --reload")
        return False
    logger.info("  Backend online: %s", health.json())
    return True


async def run_articles(articles: Sequence[Article]) -> list[Result]:
    """Analyze articles one at a time, pausing between requests, and log each result.

    Requests are sent one at a time to stay within the Gemini and DuckDuckGo rate limits.
    """
    results: list[Result] = []
    async with httpx.AsyncClient() as client:
        for article in articles:
            logger.info(
                "\n  [%s|%s] %s...", article["id"], article["category"], article["title"][:45]
            )

            result = await analyze_one(client, article)
            results.append(result)

            if result["status"] == "OK":
                verdict = "in range" if result["in_range"] == IN_RANGE_MARK else "OUT OF RANGE"
                logger.info(
                    "         Score: %s (expected %s) %s  [%ss]",
                    result["trust_score"],
                    result["expected_range"],
                    verdict,
                    result["elapsed_s"],
                )
                logger.info(
                    "         Cred:%.1f Trans:%.1f Obj:%.1f Highlights:%s",
                    result["credibility"],
                    result["transparency"],
                    result["objectivity"],
                    result["highlights"],
                )
            else:
                logger.info("         ERROR: %s", result.get("error", "Unknown")[:80])

            await asyncio.sleep(DELAY_BETWEEN_REQUESTS_S)
    return results


def ok_only(results: Sequence[Result]) -> list[Result]:
    """Return only the results whose status is `OK`."""
    return [r for r in results if r.get("status") == "OK"]


def log_summary(title: str, results: Sequence[Result]) -> None:
    """Log a run summary: counts, range hits, response times and per-category score stats.

    Also logs the separation between categories A and C and, if any article succeeded, the
    binary classification metrics.

    Args:
        title: Heading printed above the summary.
        results: All results of the run, including failed ones.
    """
    ok_results = ok_only(results)
    correct = sum(1 for r in ok_results if r.get("in_range") == IN_RANGE_MARK)

    cat_scores: dict[str, list[float]] = {}
    for r in ok_results:
        cat_scores.setdefault(r["category"], []).append(r["trust_score"])

    logger.info("\n%s", RULE)
    logger.info("  %s", title)
    logger.info(RULE)
    logger.info("  Total articles:     %d", len(results))
    logger.info("  Successful:         %d", len(ok_results))
    logger.info("  Errors:             %d", len(results) - len(ok_results))
    logger.info(
        "  In expected range:  %d/%d (%.0f%%)",
        correct,
        len(ok_results),
        correct / max(1, len(ok_results)) * 100,
    )

    if ok_results:
        times = [r["elapsed_s"] for r in ok_results]
        logger.info(
            "  Avg response time:  %.1fs (min=%.1fs, max=%.1fs)",
            statistics.mean(times),
            min(times),
            max(times),
        )

    for cat in sorted(cat_scores):
        scores = cat_scores[cat]
        logger.info(
            "  Category %s (%s):  avg=%.1f, min=%.0f, max=%.0f",
            cat,
            CATEGORY_LABELS.get(cat, cat),
            statistics.mean(scores),
            min(scores),
            max(scores),
        )

    if "A" in cat_scores and "C" in cat_scores:
        gap = statistics.mean(cat_scores["A"]) - statistics.mean(cat_scores["C"])
        logger.info(
            "  Separation A vs C:  %.1f points (%s)",
            gap,
            "good" if gap > SEPARATION_TARGET else "weak",
        )

    if ok_results:
        _log_classification_metrics(ok_results)


def _log_classification_metrics(ok_results: Sequence[Result]) -> None:
    """Log precision, recall, F1 and accuracy of a reliable/unreliable split.

    Categories B and C are the positive ("unreliable") class; an article is predicted
    unreliable when its Trust Score is below `CLASSIFICATION_THRESHOLD`.
    """
    threshold = CLASSIFICATION_THRESHOLD
    unreliable = ("B", "C")
    tp = sum(1 for r in ok_results if r["category"] in unreliable and r["trust_score"] < threshold)
    fp = sum(1 for r in ok_results if r["category"] == "A" and r["trust_score"] < threshold)
    tn = sum(1 for r in ok_results if r["category"] == "A" and r["trust_score"] >= threshold)
    fn = sum(1 for r in ok_results if r["category"] in unreliable and r["trust_score"] >= threshold)

    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    f1 = 2 * precision * recall / max(0.001, precision + recall)
    accuracy = (tp + tn) / max(1, len(ok_results))

    logger.info("\n  -- Classification Metrics (threshold=%d) --", threshold)
    logger.info("  TP=%d  FP=%d  TN=%d  FN=%d", tp, fp, tn, fn)
    logger.info("  Precision:  %.3f", precision)
    logger.info("  Recall:     %.3f", recall)
    logger.info("  F1 Score:   %.3f", f1)
    logger.info("  Accuracy:   %.3f", accuracy)


def save_results(
    results: Sequence[Result],
    *,
    timestamped_csv_prefix: str,
    json_name: str,
    latest_csv_name: str,
) -> None:
    """Save successful results as a timestamped CSV, a "latest" CSV and a JSON file.

    The JSON file is always written, even when empty; the CSV files only when at least one
    article succeeded, so a failed run does not overwrite the previous "latest" CSV.

    Args:
        results: All results of the run; only `OK` rows are saved.
        timestamped_csv_prefix: File name prefix of the CSV stamped with the current time.
        json_name: File name of the JSON output (includes the full API responses).
        latest_csv_name: File name of the CSV that always holds the most recent run.
    """
    RESULTS_DIR.mkdir(exist_ok=True)
    ok_results = ok_only(results)

    if ok_results:
        stamp = datetime.now().strftime("%Y%m%d_%H%M")
        csv_path = RESULTS_DIR / f"{timestamped_csv_prefix}_{stamp}.csv"
        _write_csv(csv_path, ok_results)
        logger.info("\n  CSV saved: %s", csv_path)

    json_path = RESULTS_DIR / json_name
    entries = [{**r, "full_response": r.get("full_response", {})} for r in ok_results]
    json_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("  JSON saved: %s", json_path)

    if ok_results:
        _write_csv(RESULTS_DIR / latest_csv_name, ok_results)


def _write_csv(path: Path, rows: Sequence[Result]) -> None:
    """Write `rows` to `path` using `CSV_FIELDS`, ignoring any extra keys."""
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
