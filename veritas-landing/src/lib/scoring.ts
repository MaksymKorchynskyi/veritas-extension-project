/**
 * Port of backend/app/services/scoring.py
 * (Beta Reputation System, Jøsang & Ismail 2002).
 *
 * Keep this file in sync with the backend: the landing page uses it for
 * every number it shows, so the mock-ups never drift from the real model.
 */

/**
 * BRS expectation E(p) = (r + W·a) / (r + s + W), as `_brs_expected()` in the backend.
 *
 * @param r - Weighted positive evidence.
 * @param s - Weighted negative evidence.
 * @param a - Base rate: the prior probability used when there is no evidence (0..1).
 * @param W - Prior weight; 2 is the non-informative prior.
 * @returns The expected trust, 0..1.
 */
export const brs = (r: number, s: number, a: number, W = 2) => (r + W * a) / (r + s + W);

/** Clamps a percentage to 0..100, like `max(0.0, min(100.0, ...))` in the backend. */
const clamp = (v: number) => Math.max(0, Math.min(100, v));

/**
 * Evidence counts that feed the model. Mirrors `ScoringInputs` in
 * backend/app/models/schemas.py, with shorter names.
 */
export interface ScoreInputs {
  /** Claims confirmed by cross-verification (`n_confirmed`). */
  confirmed: number;
  /** Claims contradicted by cross-verification (`n_contradicted`). */
  contradicted: number;
  /** Checked claims that were neither confirmed nor contradicted (`n_unverified`). */
  unverified: number;
  /** Named, attributed citations in the article (`citations_count`). */
  citations: number;
  /** Manipulative or emotionally charged phrases (`emotional_words_count`). */
  manipulative: number;
  /** Article length in words (`total_words`); sizes the objectivity window. */
  words: number;
  /** Domain reputation, 0..1 (neutral default 0.5). */
  domainTrust: number;
}

/** Criterion scores and the final Trust Score, each on a 0..100 scale. */
export interface Scores {
  credibility: number;
  transparency: number;
  objectivity: number;
  /** Weighted Trust Score, rounded to one decimal place. */
  trust: number;
  /** True when the low-credibility discount was applied. */
  discounted: boolean;
}

/**
 * Runs the full scoring model on a set of evidence counts.
 *
 * Each step mirrors one backend function: `calculate_credibility`,
 * `calculate_transparency`, `calculate_objectivity` and `aggregate_trust_score`.
 */
export function computeScores(i: ScoreInputs): Scores {
  // Credibility: confirmed claims and citations count for the article;
  // contradictions, manipulative phrases and unverified claims count against it.
  // The domain reputation is the base rate.
  const r = i.confirmed + i.citations * 0.2;
  const s = i.contradicted + i.manipulative * 0.3 + i.unverified * 0.4;
  const credibility = clamp(brs(r, s, i.domainTrust) * 100);

  // Transparency: citations are the only evidence, with a conservative base rate.
  const transparency = clamp(brs(i.citations, 0, 0.3) * 100);

  // Objectivity: a window of K observations (one per 50 words, at least 8);
  // each manipulative phrase is a negative observation, the rest are positive.
  const K = Math.max(8, Math.floor(i.words / 50));
  const sObj = Math.min(i.manipulative, K);
  const objectivity = clamp(brs(K - sObj, sObj, 0.5) * 100);

  // Trust Score: weights 50/30/20, discounted when the factual base is weak.
  let trust = 0.5 * credibility + 0.3 * transparency + 0.2 * objectivity;
  const discounted = credibility < 50;
  if (discounted) trust *= 0.5 + credibility / 100;

  return {
    credibility,
    transparency,
    objectivity,
    trust: clamp(Math.round(trust * 10) / 10),
    discounted,
  };
}

/** Score band, used to color rings, meters and verdict labels. */
export type Tone = 'high' | 'mid' | 'low';

/**
 * Maps a 0..100 score to its band: 70 and above is high, 40 and above is mid.
 * Same thresholds as the extension popup (extension/popup.js).
 */
export const scoreTone = (v: number): Tone => (v >= 70 ? 'high' : v >= 40 ? 'mid' : 'low');

/** Short verdict shown next to a score in each band. */
export const TONE_LABEL: Record<Tone, string> = {
  high: 'Credible',
  mid: 'Caution',
  low: 'High risk',
};

/**
 * The sample article used by the hero and feature mock-ups. The demo article
 * in BrowserMock.tsx is written to contain exactly this evidence.
 */
export const SAMPLE_INPUTS: ScoreInputs = {
  confirmed: 3,
  contradicted: 0,
  unverified: 1,
  citations: 4,
  manipulative: 1,
  words: 600,
  domainTrust: 0.8,
};

/** Scores of {@link SAMPLE_INPUTS}, computed once at module load. */
export const SAMPLE_SCORES = computeScores(SAMPLE_INPUTS);
