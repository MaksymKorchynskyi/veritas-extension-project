/**
 * @file Background service worker (Manifest V3) that runs article analyses.
 *
 * The popup is destroyed as soon as it closes, so the analysis itself lives here and
 * keeps running when the user clicks away. The popup only starts a run and polls for
 * progress. One run ({@link performAnalysis}):
 *   1. makes sure the content script is present in the tab (ping, inject on demand);
 *   2. asks it to extract the article (`extractContent`);
 *   3. sends the paragraphs to the backend (`POST /analyze`);
 *   4. stores the result and, when enabled, asks the content script to highlight the
 *      flagged paragraphs (`applyHighlights`).
 *
 * Progress is published as a per-tab {@link AnalysisState}. The popup polls it through
 * `GET_STATE`; parsed_text.html reads the `state_<tabId>` key directly.
 *
 * `chrome.storage.local` layout (`<key>` is the value returned by {@link getStorageKey}):
 *   - `state_<tabId>`        {@link AnalysisState} of the latest run in that tab;
 *   - `<key>`                {@link AnalysisResponse} for the article URL;
 *   - `timestamp_<key>`      time the result was stored, in ms since the epoch;
 *   - `paragraphs_<key>`     the {@link Paragraph}s that were sent to the backend;
 *   - `url_<key>`, `title_<key>`  article URL and title;
 *   - `appLanguage`, `highlightsEnabled`  user settings written by the popup.
 *
 * Storage is kept bounded: results are pruned by age and count ({@link pruneStoredResults}),
 * a tab's state is removed when the tab closes or navigates, and states left over from a
 * previous browser session are removed at startup.
 *
 * The `Paragraph` type is documented in content.js, which produces it.
 */

/**
 * A highlight returned by the backend (`Highlight` in backend/app/models/schemas.py).
 *
 * @typedef {Object} Highlight
 * @property {number} paragraph_id - `data-veritas-id` of the paragraph to highlight.
 * @property {'warning'|'risk'} severity - `warning` for bias or unverified claims,
 *     `risk` for manipulation or claims contradicted by cross-verification.
 * @property {string} category - Short label of the problem.
 * @property {string} reason - One or two sentence explanation.
 */

/**
 * Response of `POST /analyze` (`AnalysisResponse` in backend/app/models/schemas.py).
 * Only the fields the extension reads are listed.
 *
 * @typedef {Object} AnalysisResponse
 * @property {number} trust_score - Final trust score, 0-100.
 * @property {{credibility: number, transparency: number, objectivity: number}} criteria
 *     Per-criterion scores, 0-100.
 * @property {string} explainer - Human-readable summary of the analysis.
 * @property {Highlight[]} highlights - Problematic paragraphs.
 * @property {Object|null} scoring_inputs - Raw inputs of the scoring formulas; `null` when
 *     the backend fell back to a neutral answer.
 * @property {Object[]} extracted_claims - Claims extracted and cross-verified.
 */

/**
 * Progress of the latest analysis in a tab, stored under `state_<tabId>`.
 *
 * @typedef {Object} AnalysisState
 * @property {'analyzing'|'complete'|'error'} status - Current phase of the run.
 * @property {number} [step] - Progress step shown by the popup: 1 = extracting,
 *     2 = waiting for the backend, 3 = done.
 * @property {string} message - Progress description, or the error message.
 * @property {string} [url] - URL of the analyzed tab (absent on errors).
 * @property {AnalysisResponse} [result] - Backend response, once complete.
 * @property {Paragraph[]} [extractedParagraphs] - Paragraphs sent to the backend.
 * @property {string} [articleTitle] - Article title found by the extractor.
 */

/*
 * Classic (non-module) service worker: importScripts() makes the globals of config.js,
 * such as VERITAS_API_BASE_URL, available here.
 */
importScripts('config.js');

/** A stored result is reused instead of re-analyzing the page for 1 hour (in ms). */
const RESULT_CACHE_TTL_MS = 60 * 60 * 1000;

/**
 * Stored results are deleted after 7 days (in ms). Until then parsed_text.html can still
 * show them, e.g. when it is reloaded after the article's tab was closed.
 */
const RESULT_RETENTION_MS = 7 * 24 * 60 * 60 * 1000;

/**
 * At most this many results are kept; older ones are deleted first. Every result also
 * stores the article's paragraphs, and `chrome.storage.local` has a quota (10 MB by
 * default), so an unbounded history would eventually make saving fail.
 */
const MAX_STORED_RESULTS = 50;


// Storage helpers

/**
 * Derives the `chrome.storage.local` key under which the result for a URL is cached.
 *
 * The URL is hashed (first 128 bits of its SHA-256, hex-encoded) to get a short key of
 * fixed length. If Web Crypto fails, a Base64 prefix of the URL is used instead.
 *
 * @param {string} url - Article URL.
 * @returns {Promise<string>} A key of the form `analysis_<hash>`.
 */
async function getStorageKey(url) {
    if (!url) return 'analysis_unknown';

    try {
        const encoder = new TextEncoder();
        const data = encoder.encode(url);
        const hashBuffer = await crypto.subtle.digest('SHA-256', data);
        const hashArray = Array.from(new Uint8Array(hashBuffer));
        const hashHex = hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
        return `analysis_${hashHex.substring(0, 32)}`;
    } catch (e) {
        console.warn('[VERITAS BG] Hash failed, using fallback:', e.message);
        return `analysis_${btoa(url).substring(0, 40)}`;
    }
}

/**
 * Publishes the progress of the analysis running in a tab.
 *
 * @param {number} tabId - Tab the analysis belongs to.
 * @param {AnalysisState} state - New state; replaces the previous one.
 * @returns {Promise<void>}
 */
async function setAnalysisState(tabId, state) {
    const key = `state_${tabId}`;
    await chrome.storage.local.set({ [key]: state });
    console.log('[VERITAS BG] State set:', key, state.status);
}

/**
 * Reads the progress of the latest analysis in a tab.
 *
 * @param {number} tabId - Tab to look up.
 * @returns {Promise<AnalysisState|null>} The stored state, or `null` if there is none.
 */
async function getAnalysisState(tabId) {
    const key = `state_${tabId}`;
    const result = await chrome.storage.local.get([key]);
    return result[key] || null;
}

/**
 * Caches an analysis result for a URL, together with the data parsed_text.html needs to
 * show it later: the extracted paragraphs, the URL and the title.
 *
 * @param {string} url - Article URL the result belongs to.
 * @param {AnalysisResponse} data - Backend response.
 * @param {Paragraph[]} [extractedParagraphs] - Paragraphs sent to the backend.
 * @param {string} [articleTitle] - Article title.
 * @returns {Promise<void>}
 */
async function saveAnalysisResult(url, data, extractedParagraphs, articleTitle) {
    const key = await getStorageKey(url);
    const storagePayload = {
        [key]: data,
        [`timestamp_${key}`]: Date.now()
    };
    if (extractedParagraphs) {
        storagePayload[`paragraphs_${key}`] = extractedParagraphs;
        storagePayload[`url_${key}`] = url;
    }
    if (articleTitle) {
        storagePayload[`title_${key}`] = articleTitle;
    }
    await chrome.storage.local.set(storagePayload);
    console.log('[VERITAS BG] Result saved for:', url.substring(0, 50));

    try {
        await pruneStoredResults();
    } catch (e) {
        // Pruning is housekeeping; the result itself is already saved.
        console.warn('[VERITAS BG] Could not prune stored results:', e.message);
    }
}

/**
 * Deletes stored results older than {@link RESULT_RETENTION_MS} and, beyond that, all but
 * the {@link MAX_STORED_RESULTS} most recent ones, together with their companion keys
 * (`timestamp_`, `paragraphs_`, `url_` and `title_`).
 *
 * @returns {Promise<number>} Number of results deleted.
 */
async function pruneStoredResults() {
    const stored = await chrome.storage.local.get(null);
    const now = Date.now();

    const results = Object.keys(stored)
        .filter(key => key.startsWith('analysis_'))
        .map(key => ({ key, storedAt: Number(stored[`timestamp_${key}`]) || 0 }))
        .sort((a, b) => b.storedAt - a.storedAt);

    const doomed = results.filter(
        (entry, rank) => rank >= MAX_STORED_RESULTS || now - entry.storedAt > RESULT_RETENTION_MS
    );
    if (doomed.length === 0) return 0;

    await chrome.storage.local.remove(doomed.flatMap(({ key }) => [
        key, `timestamp_${key}`, `paragraphs_${key}`, `url_${key}`, `title_${key}`
    ]));
    console.log('[VERITAS BG] Pruned', doomed.length, 'stored result(s)');
    return doomed.length;
}

/**
 * Removes the analysis states of every tab. Used at browser startup: tab IDs are not
 * stable across sessions, so states saved in a previous session belong to no tab.
 *
 * @returns {Promise<void>}
 */
async function clearAllTabStates() {
    const stored = await chrome.storage.local.get(null);
    const stateKeys = Object.keys(stored).filter(key => key.startsWith('state_'));
    if (stateKeys.length > 0) {
        await chrome.storage.local.remove(stateKeys);
    }
}

/**
 * Returns the cached result for a URL if it is younger than {@link RESULT_CACHE_TTL_MS}.
 *
 * Older results are not reused here but stay available to `GET_CACHED_FULL` until
 * {@link pruneStoredResults} deletes them.
 *
 * @param {string} url - Article URL.
 * @returns {Promise<AnalysisResponse|null>} The cached result, or `null` when it is
 *     missing or expired.
 */
async function getAnalysisResult(url) {
    const key = await getStorageKey(url);
    const result = await chrome.storage.local.get([key, `timestamp_${key}`]);

    if (result[key]) {
        const timestamp = result[`timestamp_${key}`] || 0;
        const age = Date.now() - timestamp;
        if (age < RESULT_CACHE_TTL_MS) {
            console.log('[VERITAS BG] Cache hit for:', url.substring(0, 50));
            return result[key];
        }
    }
    return null;
}


// Analysis pipeline

/**
 * Runs one full analysis of the article open in a tab.
 *
 * Progress and the outcome are published with {@link setAnalysisState}, so callers do
 * not need to wait for the returned promise; the message handler does not.
 *
 * @param {number} tabId - Tab that shows the article.
 * @param {string} tabUrl - URL of that tab; used as the cache key for the result.
 * @returns {Promise<AnalysisResponse>} The backend response.
 * @throws {Error} When extraction or the backend request fails. The error state is
 *     stored before the error is rethrown.
 */
async function performAnalysis(tabId, tabUrl) {
    console.log('[VERITAS BG] Starting analysis for tab:', tabId);

    try {
        await setAnalysisState(tabId, {
            status: 'analyzing',
            step: 1,
            message: 'Extracting content...',
            url: tabUrl
        });

        let extractedData;

        // The manifest injects the content script into every page, but it is missing from
        // tabs that were open before the extension was installed or reloaded. Ping first
        // and inject it on demand.
        let scriptReady = false;
        try {
            const pingResponse = await chrome.tabs.sendMessage(tabId, { action: 'ping' });
            scriptReady = pingResponse?.pong === true;
            console.log('[VERITAS BG] Ping result:', scriptReady);
        } catch (e) {
            console.log('[VERITAS BG] Ping failed, will inject script');
        }

        if (!scriptReady) {
            try {
                await chrome.scripting.executeScript({
                    target: { tabId },
                    files: ['Readability.js', 'content.js']
                });
                // Short grace period (300 ms) before messaging the freshly injected script.
                await new Promise(r => setTimeout(r, 300));
                console.log('[VERITAS BG] Script injected');
            } catch (injectErr) {
                // Injection is refused on restricted pages (chrome://, the Web Store, ...).
                // The extraction request below then fails with a user-facing message.
                console.log('[VERITAS BG] Script inject failed:', injectErr.message);
            }
        }

        // Two failures get their own message: no content script answers (restricted page,
        // or a page that needs a reload), or the script answers but found no article text.
        // content.js reports `success: false` only when even its fallback extraction found
        // no text block long enough to analyze.
        let response;
        try {
            response = await chrome.tabs.sendMessage(tabId, { action: 'extractContent' });
        } catch (msgErr) {
            console.error('[VERITAS BG] Message error:', msgErr.message);
        }
        if (!response) {
            throw new Error('Cannot connect to page. Please refresh and try again.');
        }
        if (!response.success) {
            console.warn('[VERITAS BG] Extraction failed:', response.error);
            throw new Error('Not enough text on this page. Try on an article page.');
        }
        extractedData = response.data;

        console.log('[VERITAS BG] Extracted:', extractedData.paragraphs.length, 'paragraphs');

        await setAnalysisState(tabId, {
            status: 'analyzing',
            step: 2,
            message: 'Analyzing with AI...',
            url: tabUrl
        });

        // Language of the generated texts (explainer, highlight labels); Ukrainian by default.
        const storage = await chrome.storage.local.get(['appLanguage']);
        const lang = storage.appLanguage || 'uk';

        // Request body follows `AnalysisRequest` in backend/app/models/schemas.py.
        const apiResponse = await fetch(`${VERITAS_API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: extractedData.url,
                title: extractedData.title,
                html_content: extractedData.html_content,
                paragraphs: extractedData.paragraphs,
                language: lang
            })
        });

        // FastAPI puts the reason in `detail`: a string for HTTPException (400), a list of
        // validation errors for 422. The body may also be missing or not JSON at all.
        if (!apiResponse.ok) {
            const err = await apiResponse.json().catch(() => ({}));
            let errMsg = err.detail || `Server error: ${apiResponse.status}`;
            if (typeof errMsg === 'object') {
                errMsg = JSON.stringify(errMsg);
            }
            throw new Error(errMsg);
        }

        const analysisResult = await apiResponse.json();
        console.log('[VERITAS BG] Analysis complete, score:', analysisResult.trust_score);

        await saveAnalysisResult(tabUrl, analysisResult, extractedData.paragraphs, extractedData.title);

        await setAnalysisState(tabId, {
            status: 'complete',
            step: 3,
            message: 'Analysis complete',
            result: analysisResult,
            url: tabUrl,
            extractedParagraphs: extractedData.paragraphs,
            articleTitle: extractedData.title
        });

        // Highlighting is best effort: the result is already stored, so a failure here
        // (tab closed or navigated away) must not turn the run into an error.
        if (analysisResult.highlights?.length > 0) {
            try {
                // Highlights are on unless the user switched them off in the popup settings.
                const hlSetting = await chrome.storage.local.get(['highlightsEnabled']);
                const hlEnabled = hlSetting.highlightsEnabled !== false;
                if (hlEnabled) {
                    await chrome.tabs.sendMessage(tabId, {
                        action: 'applyHighlights',
                        highlights: analysisResult.highlights
                    });
                    console.log('[VERITAS BG] Highlights applied:', analysisResult.highlights.length);
                } else {
                    console.log('[VERITAS BG] Highlights disabled by user, skipping DOM injection');
                }
            } catch (e) {
                console.warn('[VERITAS BG] Could not apply highlights:', e.message);
            }
        }

        return analysisResult;

    } catch (error) {
        console.error('[VERITAS BG] Analysis error:', error);
        await setAnalysisState(tabId, {
            status: 'error',
            message: error.message
        });
        throw error;
    }
}


// Event listeners

/*
 * Runtime message API used by popup.js and parsed_text.js (`request.action`):
 *   - START_ANALYSIS  {tabId, tabUrl} -> {started: true}
 *         Starts performAnalysis() and answers immediately; progress is polled.
 *   - GET_STATE       {tabId}         -> {state: AnalysisState|null}
 *   - GET_CACHED      {url}           -> {result: AnalysisResponse|null}
 *         Only results younger than RESULT_CACHE_TTL_MS (see getAnalysisResult()).
 *   - GET_CACHED_FULL {url}           -> {found: false} or
 *         {found: true, result, extractedParagraphs, url, articleTitle, status: 'complete'}
 *         Everything parsed_text.html needs to render a stored result, whatever its age
 *         (results are kept until pruneStoredResults() deletes them).
 *   - CLEAR_STATE     {tabId}         -> {cleared: true}
 *
 * Returning `true` keeps the message channel open until sendResponse() is called
 * asynchronously; `false` means the response was already sent (or none is coming).
 */
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log('[VERITAS BG] Message received:', request.action);

    if (request.action === 'START_ANALYSIS') {
        const { tabId, tabUrl } = request;

        // Fire and forget: the outcome reaches the popup through the stored state.
        performAnalysis(tabId, tabUrl)
            .then(result => {
                console.log('[VERITAS BG] Analysis finished successfully');
            })
            .catch(error => {
                console.error('[VERITAS BG] Analysis failed:', error.message);
            });

        sendResponse({ started: true });
        return false;
    }

    if (request.action === 'GET_STATE') {
        const { tabId } = request;
        getAnalysisState(tabId).then(state => {
            sendResponse({ state });
        });
        return true;
    }

    if (request.action === 'GET_CACHED') {
        const { url } = request;
        getAnalysisResult(url).then(result => {
            sendResponse({ result });
        });
        return true;
    }

    if (request.action === 'GET_CACHED_FULL') {
        const { url } = request;
        (async () => {
            const key = await getStorageKey(url);
            const result = await chrome.storage.local.get([key, `paragraphs_${key}`, `url_${key}`, `title_${key}`, `timestamp_${key}`]);
            if (result[key]) {
                sendResponse({
                    found: true,
                    result: result[key],
                    extractedParagraphs: result[`paragraphs_${key}`] || null,
                    url: result[`url_${key}`] || url,
                    articleTitle: result[`title_${key}`] || '',
                    status: 'complete'
                });
            } else {
                sendResponse({ found: false });
            }
        })();
        return true;
    }

    if (request.action === 'CLEAR_STATE') {
        const { tabId } = request;
        chrome.storage.local.remove([`state_${tabId}`]).then(() => {
            sendResponse({ cleared: true });
        });
        return true;
    }

    return false;
});

/*
 * Forget a tab's analysis state when it navigates to another URL, so the popup does not
 * show the previous article's progress or result. Cached results stay keyed by URL.
 */
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    if (changeInfo.url) {
        console.log('[VERITAS BG] Tab', tabId, 'navigated to:', changeInfo.url.substring(0, 60));
        chrome.storage.local.remove([`state_${tabId}`]);
    }
});

/* Forget a tab's analysis state when the tab is closed; nothing can display it anymore. */
chrome.tabs.onRemoved.addListener((tabId) => {
    chrome.storage.local.remove([`state_${tabId}`]);
});

/*
 * On browser startup, drop the tab states of the previous session (tab IDs are reused
 * across sessions) and prune old results.
 */
chrome.runtime.onStartup.addListener(async () => {
    try {
        await clearAllTabStates();
        await pruneStoredResults();
    } catch (e) {
        console.warn('[VERITAS BG] Startup cleanup failed:', e.message);
    }
});

/*
 * On install or update, prune old results; this also cleans up the unbounded history
 * kept by earlier versions of the extension.
 */
chrome.runtime.onInstalled.addListener(async () => {
    console.log('[VERITAS BG] Extension installed/updated');
    try {
        await pruneStoredResults();
    } catch (e) {
        console.warn('[VERITAS BG] Install cleanup failed:', e.message);
    }
});

console.log('[VERITAS BG] Service worker loaded');