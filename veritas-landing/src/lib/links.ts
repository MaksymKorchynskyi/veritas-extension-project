/**
 * External URLs and in-page navigation shared by the landing page components.
 *
 * Repository file links use `blob/HEAD/...` so they always resolve to the
 * default branch, whatever it is called.
 */

/**
 * Canonical URL of the deployed site (GitHub Pages). Keep in sync with the
 * `canonical` and `og:*` URLs in index.html.
 */
export const SITE_URL = 'https://maksymkorchynskyi.github.io/veritas-extension-project/';

/** GitHub repository; the base of every link below. */
const REPO = 'https://github.com/MaksymKorchynskyi/veritas-extension-project';

/**
 * Deep links into the repository. The `#...` fragments are README section
 * anchors, so they must follow the README headings if those are renamed.
 */
export const LINKS = {
  repo: REPO,
  readme: `${REPO}#readme`,
  readmeUk: `${REPO}/blob/HEAD/README.uk.md`,
  quickStart: `${REPO}#quick-start`,
  api: `${REPO}#api`,
  scoring: `${REPO}#scoring-model`,
  benchmarks: `${REPO}#benchmarks`,
  limitations: `${REPO}#limitations`,
  contributing: `${REPO}#contributing`,
  issues: `${REPO}/issues`,
  license: `${REPO}/blob/HEAD/LICENSE`,
  scoringSource: `${REPO}/blob/HEAD/backend/app/services/scoring.py`,
} as const;

/** Shell command shown, and copied, in the quick start and the footer. */
export const CLONE_COMMAND = `git clone ${REPO}.git`;

/**
 * In-page anchors, shared by the header and the footer. Each `href` must match
 * the `id` of a section component (Features, HowItWorks, Scoring, Steps).
 */
export const NAV = [
  { href: '#features', label: 'Features' },
  { href: '#how-it-works', label: 'How it works' },
  { href: '#scoring', label: 'Scoring' },
  { href: '#quick-start', label: 'Quick start' },
] as const;
