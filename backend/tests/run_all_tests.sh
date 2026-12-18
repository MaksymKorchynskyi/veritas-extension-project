#!/usr/bin/env bash
# Run the VERITAS backend tests and benchmarks.
#
# Usage (from any directory; the script switches to backend/ itself):
#
#   tests/run_all_tests.sh [all|unit|bench|charts]
#
# Modes:
#   unit   - offline unit tests (pytest); no Gemini API key required
#   bench  - API benchmark on 50 ISOT articles (needs a running server with GEMINI_API_KEY)
#   charts - charts from the latest benchmark results
#   all    - all of the above (default), then prints the path of the manual E2E dashboard
#
# Run it with the backend virtualenv active, so `python` resolves to the project interpreter.
set -euo pipefail

# Resolve paths relative to backend/, regardless of the caller's working directory.
cd "$(dirname "$0")/.."

mode="${1:-all}"

if [[ "$mode" == "all" || "$mode" == "unit" ]]; then
    echo "--- Step 1: unit tests ---"
    python -m pytest -q
fi

if [[ "$mode" == "all" || "$mode" == "bench" ]]; then
    echo "--- Step 2: API benchmark (ISOT, 50 articles) ---"
    python -m tests.benchmark_articles
fi

if [[ "$mode" == "all" || "$mode" == "charts" ]]; then
    echo "--- Step 3: charts ---"
    python -m tests.visualize_results
fi

if [[ "$mode" == "all" ]]; then
    echo "--- Step 4: manual E2E dashboard ---"
    echo "Open in a browser: file://$(pwd)/tests/test_dashboard.html"
fi

echo "Done."
