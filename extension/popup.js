/**
 * @file Controller of the toolbar popup (popup.html): starts analyses and shows results.
 *
 * The popup is destroyed every time it closes, so it holds no analysis logic and no
 * long-lived state. It:
 *   - asks background.js to start an analysis (`START_ANALYSIS`) and polls the tab's
 *     state (`GET_STATE`) every 500 ms until it is `complete` or `error`;
 *   - shows a cached result for the current URL immediately (`GET_CACHED`);
 *   - talks to the content script of the active tab directly for highlight navigation
 *     and toggling (`scrollToHighlight`, `toggleHighlights`);
 *   - stores the user settings (`appLanguage`, `highlightsEnabled`) in
 *     `chrome.storage.local`, where background.js reads them;
 *   - opens parsed_text.html (extracted text, scoring details, benchmarks) in a new tab.
 *
 * The screens are mutually exclusive `<section>`s in popup.html, switched by
 * {@link showState}. VERITAS_API_BASE_URL comes from config.js, which popup.html loads
 * first. The `AnalysisResponse`, `AnalysisState` and `Highlight` types are documented in
 * background.js.
 */


/* -------------------------------------------------------------------------- */
/* DOM references and state                                                   */
/* -------------------------------------------------------------------------- */

/**
 * Elements of popup.html, looked up once. The script tag sits at the end of `<body>`,
 * so all of them exist by the time this runs.
 */
const el = {
    analyzeBtn: document.getElementById('analyzeBtn'),
    reanalyzeBtn: document.getElementById('reanalyzeBtn'),
    retryBtn: document.getElementById('retryBtn'),
    toggleDetails: document.getElementById('toggleDetails'),
    resetBtn: document.getElementById('resetBtn'), // "Cancel" on the analyzing screen
    settingsBtn: document.getElementById('settingsBtn'),
    backToAnalysisBtn: document.getElementById('backToAnalysisBtn'),
    languageSelect: document.getElementById('languageSelect'),
    highlightsToggle: document.getElementById('highlightsToggle'),
    
    stateInitial: document.getElementById('stateInitial'),
    stateAnalyzing: document.getElementById('stateAnalyzing'),
    stateResults: document.getElementById('stateResults'),
    stateError: document.getElementById('stateError'),
    stateSettings: document.getElementById('stateSettings'),

    statusText: document.getElementById('statusText'),
    dot1: document.getElementById('dot1'),
    dot2: document.getElementById('dot2'),
    dot3: document.getElementById('dot3'),

    heroScore: document.getElementById('heroScore'),
    heroScoreWrapper: document.getElementById('heroScoreWrapper'),
    scoreValue: document.getElementById('scoreValue'),
    scoreRingFill: document.getElementById('scoreRingFill'),
    detailsPanel: document.getElementById('detailsPanel'),
    radarChartContainer: document.getElementById('radarChartContainer'),
    metricAccuracy: document.getElementById('metricAccuracy'),
    metricSource: document.getElementById('metricSource'),
    metricObjectivity: document.getElementById('metricObjectivity'),
    explainerText: document.getElementById('explainerText'),

    highlightNavigator: document.getElementById('highlightNavigator'),
    badgeWarnings: document.getElementById('badgeWarnings'),
    badgeRisks: document.getElementById('badgeRisks'),
    warningCount: document.getElementById('warningCount'),
    riskCount: document.getElementById('riskCount'),
    navControls: document.getElementById('navControls'),
    prevHighlight: document.getElementById('prevHighlight'),
    nextHighlight: document.getElementById('nextHighlight'),
    navPosition: document.getElementById('navPosition'),

    errorText: document.getElementById('errorText'),

    connectionDot: document.getElementById('connectionDot'),
    connectionText: document.getElementById('connectionText')
};

/** ID of the active tab when the popup opened. @type {?number} */
let currentTabId = null;
/** URL of that tab; also the key of its cached result. @type {?string} */
let currentTabUrl = null;
/** Timer of the state polling loop (see startPolling()). @type {?number} */
let pollInterval = null;
/** Highlights of the result on screen, in the order the API returned them. @type {Highlight[]} */
let currentHighlights = [];
/** Index into currentHighlights shown by the highlight navigator. @type {number} */
let currentHighlightIndex = 0;

/** Timer that rotates the loading messages. @type {?number} */
let loadingStatusTimer = null;
/** Index of the loading message on screen. @type {number} */
let loadingStatusIndex = 0;


/* -------------------------------------------------------------------------- */
/* Localization                                                               */
/* -------------------------------------------------------------------------- */

/**
 * UI strings by language code. The keys match the `data-i18n` attributes in popup.html;
 * see applyTranslations(). Strings set from code (connection status, navigator
 * position, error messages) are not translated.
 */
const translations = {
    "uk": {
        "tagline": "Аналізатор Достовірності Новин",
        "analyze_article": "Аналізувати Цю Статтю",
        "hint_click": "Натисніть, щоб оцінити достовірність",
        "extracting_content": "Витягуємо контент...",
        "cancel": "Скасувати",
        "trust_score": "Рейтинг Довіри",
        "view_breakdown": "Показати деталі",
        "hide_details": "Приховати деталі",
        "found_issues": "Знайдені Проблеми",
        "warnings": "Попередження",
        "high_risk": "Ризики",
        "credibility": "Достовірність",
        "transparency": "Прозорість",
        "objectivity": "Об'єктивність Подачі",
        "analyze_again": "Аналізувати Знову",
        "try_again": "Спробувати Знову",
        "checking": "Перевірка...",
        "settings_title": "Налаштування",
        "language_label": "Мова Додатку",
        "highlights_label": "Підсвічування Статей",
        "back_to_analysis": "Повернутись до Аналізу"
    },
    "en": {
        "tagline": "News Credibility Analyzer",
        "analyze_article": "Analyze This Article",
        "hint_click": "Click to assess article credibility",
        "extracting_content": "Extracting content...",
        "cancel": "Cancel",
        "trust_score": "Trust Score",
        "view_breakdown": "View Detailed Breakdown",
        "hide_details": "Hide Details",
        "found_issues": "Found Issues",
        "warnings": "Warnings",
        "high_risk": "High Risk",
        "credibility": "Credibility",
        "transparency": "Transparency",
        "objectivity": "Objectivity",
        "analyze_again": "Analyze Again",
        "try_again": "Try Again",
        "checking": "Checking...",
        "settings_title": "Settings",
        "language_label": "App Language",
        "highlights_label": "Article Highlights",
        "back_to_analysis": "Back to Analysis"
    }
};

/** Active UI language; Ukrainian unless the user picked another one in the settings. */
let currentLanguage = 'uk';


/**
 * Messages rotated on the analyzing screen while the backend works. They only keep the
 * wait engaging: the backend reports no progress, so they do not show the real stage.
 */
const loadingMessages = {
    "uk": [
        "Аналіз структури документа...",
        "Виявлення іменованих сутностей...",
        "Перехресна верифікація тез...",
        "Аналіз логічної послідовності...",
        "Синтез Veritas Trust Score..."
    ],
    "en": [
        "Parsing document structure...",
        "Extracting named entities...",
        "Cross-verifying extracted claims...",
        "Analyzing logical consistency...",
        "Synthesizing Veritas Trust Score..."
    ]
};

/**
 * Shows the loading messages one after another, changing every 1.8 s and starting over
 * at the end. Falls back to English for a language without messages.
 */
function startLoadingStatusCycle() {
    stopLoadingStatusCycle();
    loadingStatusIndex = 0;

    const messages = loadingMessages[currentLanguage] || loadingMessages["en"];
    setStatusTextAnimated(messages[0]);

    loadingStatusTimer = setInterval(() => {
        loadingStatusIndex = (loadingStatusIndex + 1) % messages.length;
        setStatusTextAnimated(messages[loadingStatusIndex]);
    }, 1800);
}

/** Stops rotating the loading messages. Safe to call when it is not running. */
function stopLoadingStatusCycle() {
    if (loadingStatusTimer) {
        clearInterval(loadingStatusTimer);
        loadingStatusTimer = null;
    }
}


/**
 * Replaces the status line with a cross-fade: fade out, swap the text, fade back in.
 * The 300 ms delay matches the opacity transition of `.status-text` in styles.css.
 *
 * @param {string} text - New status text.
 */
function setStatusTextAnimated(text) {
    if (!el.statusText) return;
    el.statusText.classList.add('fade-out');
    setTimeout(() => {
        el.statusText.textContent = text;
        el.statusText.classList.remove('fade-out');
    }, 300);
}


/* -------------------------------------------------------------------------- */
/* Score visualizations                                                       */
/* -------------------------------------------------------------------------- */

/**
 * Circumference of the score ring in SVG units. The radius (62) must match `r` of the
 * ring circles in popup.html, and the result the `stroke-dasharray` in styles.css.
 */
const RING_CIRCUMFERENCE = 2 * Math.PI * 62; // ≈ 389.56


/**
 * Animates the score ring and the number inside it from 0 to the score.
 *
 * The ring is drawn by a dashed stroke whose offset shrinks from the full circumference
 * (empty ring) to `circumference × (1 − score / 100)`. Both the ring and the counter use
 * an ease-out cubic curve. The color class (high, mid, low) is set right away.
 *
 * @param {number} targetScore - Trust score, 0-100.
 * @param {number} [duration=1500] - Animation length in milliseconds.
 */
function animateScoreRing(targetScore, duration = 1500) {
    const ringFill = el.scoreRingFill;
    const scoreDisplay = el.scoreValue;
    if (!ringFill || !scoreDisplay) return;

    const colorClass = getScoreClass(targetScore);
    ringFill.classList.remove('score-high', 'score-mid', 'score-low');
    ringFill.classList.add(colorClass);

    el.heroScore?.classList.remove('score-high', 'score-mid', 'score-low');
    el.heroScore?.classList.add(colorClass);

    const startTime = performance.now();
    const fraction = Math.max(0, Math.min(targetScore, 100)) / 100;
    const targetOffset = RING_CIRCUMFERENCE * (1 - fraction);

    /**
     * Renders one animation frame.
     *
     * @param {DOMHighResTimeStamp} now - Frame time from requestAnimationFrame().
     */
    function tick(now) {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);

        // Ease-out cubic: fast at first, settling gently on the final value.
        const ease = 1 - Math.pow(1 - progress, 3);

        const currentOffset = RING_CIRCUMFERENCE - (RING_CIRCUMFERENCE - targetOffset) * ease;
        ringFill.setAttribute('stroke-dashoffset', currentOffset.toFixed(2));

        const currentValue = Math.round(targetScore * ease);
        scoreDisplay.textContent = currentValue;

        if (progress < 1) {
            requestAnimationFrame(tick);
        } else {
            // Snap to the exact final values to avoid rounding leftovers.
            ringFill.setAttribute('stroke-dashoffset', targetOffset.toFixed(2));
            scoreDisplay.textContent = Math.round(targetScore);
        }
    }

    ringFill.setAttribute('stroke-dashoffset', RING_CIRCUMFERENCE.toFixed(2));
    scoreDisplay.textContent = '0';

    requestAnimationFrame(tick);
}


/**
 * Draws a three-axis radar chart of the criterion scores as an inline SVG.
 *
 * The chart has reference rings at 25/50/75/100 %, one spoke per criterion, the score
 * polygon with a dot on each vertex, and a label with the rounded value at the end of
 * each spoke. Colors come from the CSS custom properties in styles.css (with hard-coded
 * fallbacks); the polygon takes the high/mid/low color of the average score, using the
 * same thresholds as getScoreClass(). Any previous chart is replaced.
 *
 * @param {{accuracy: number, authority: number, objectivity: number}} scores
 *     Criterion scores, 0-100: credibility, transparency and objectivity, in that order.
 */
function drawRadarChart(scores) {
    const container = el.radarChartContainer;
    if (!container) return;

    container.innerHTML = '';

    // Geometry in SVG units. The viewBox is slightly larger than the rendered size
    // (200 px) to leave room for the labels outside the outermost ring.
    const size = 210;
    const cx = size / 2;
    const cy = size / 2;
    const maxRadius = 80; // Radius of the outermost (100 %) ring.
    const labels = ['Accuracy', 'Authority', 'Objectivity'];
    const values = [
        Math.max(0, Math.min(scores.accuracy || 0, 100)),
        Math.max(0, Math.min(scores.authority || 0, 100)),
        Math.max(0, Math.min(scores.objectivity || 0, 100))
    ];

    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', `0 0 ${size} ${size}`);
    svg.setAttribute('width', '200');
    svg.setAttribute('height', '200');
    svg.style.display = 'block';

    const style = getComputedStyle(document.documentElement);
    const borderAccent = style.getPropertyValue('--border-accent').trim() || '#8D6E63';
    const textSecondary = style.getPropertyValue('--text-secondary').trim() || '#795548';
    const textPrimary = style.getPropertyValue('--text-primary').trim() || '#3E2723';

    const avgScore = values.reduce((a, b) => a + b, 0) / values.length;
    let fillColor, strokeColor;
    if (avgScore >= 70) {
        fillColor = style.getPropertyValue('--score-high').trim() || '#33691E';
        strokeColor = fillColor;
    } else if (avgScore >= 40) {
        fillColor = style.getPropertyValue('--score-mid').trim() || '#C58940';
        strokeColor = fillColor;
    } else {
        fillColor = style.getPropertyValue('--score-low').trim() || '#8D2D24';
        strokeColor = fillColor;
    }

    /**
     * Returns the point at `radius` on spoke `index`. Spokes are 120° apart and the
     * first one points straight up.
     *
     * @param {number} index - Spoke index: 0, 1 or 2.
     * @param {number} radius - Distance from the center in SVG units.
     * @returns {{x: number, y: number}} SVG coordinates.
     */
    function getPoint(index, radius) {
        const angle = (2 * Math.PI * index) / 3 - Math.PI / 2;
        return {
            x: cx + radius * Math.cos(angle),
            y: cy + radius * Math.sin(angle)
        };
    }

    /**
     * Builds the `points` attribute of a triangle whose vertices lie at `radius` on
     * every spoke.
     *
     * @param {number} radius - Distance of the vertices from the center.
     * @returns {string} Space-separated `x,y` pairs.
     */
    function polygonPoints(radius) {
        return Array.from({ length: 3 }, (_, i) => {
            const p = getPoint(i, radius);
            return `${p.x.toFixed(2)},${p.y.toFixed(2)}`;
        }).join(' ');
    }

    // Reference rings at 25, 50, 75 and 100 %.
    const rings = [0.25, 0.5, 0.75, 1.0];
    rings.forEach(frac => {
        const polygon = document.createElementNS(ns, 'polygon');
        polygon.setAttribute('points', polygonPoints(maxRadius * frac));
        polygon.setAttribute('fill', 'none');
        polygon.setAttribute('stroke', borderAccent);
        polygon.setAttribute('stroke-opacity', '0.2');
        polygon.setAttribute('stroke-width', '1');
        svg.appendChild(polygon);
    });

    // Spokes from the center to the outermost ring.
    for (let i = 0; i < 3; i++) {
        const p = getPoint(i, maxRadius);
        const line = document.createElementNS(ns, 'line');
        line.setAttribute('x1', cx);
        line.setAttribute('y1', cy);
        line.setAttribute('x2', p.x.toFixed(2));
        line.setAttribute('y2', p.y.toFixed(2));
        line.setAttribute('stroke', borderAccent);
        line.setAttribute('stroke-opacity', '0.2');
        line.setAttribute('stroke-width', '1');
        svg.appendChild(line);
    }

    // The score polygon: each vertex sits at score% of the way along its spoke.
    const dataPoints = values.map((v, i) => {
        const r = (v / 100) * maxRadius;
        const p = getPoint(i, r);
        return `${p.x.toFixed(2)},${p.y.toFixed(2)}`;
    }).join(' ');

    const dataPolygon = document.createElementNS(ns, 'polygon');
    dataPolygon.setAttribute('points', dataPoints);
    dataPolygon.setAttribute('fill', fillColor);
    dataPolygon.setAttribute('fill-opacity', '0.15');
    dataPolygon.setAttribute('stroke', strokeColor);
    dataPolygon.setAttribute('stroke-width', '2');
    dataPolygon.setAttribute('stroke-linejoin', 'round');
    svg.appendChild(dataPolygon);

    // A dot on every vertex of the score polygon.
    values.forEach((v, i) => {
        const r = (v / 100) * maxRadius;
        const p = getPoint(i, r);
        const circle = document.createElementNS(ns, 'circle');
        circle.setAttribute('cx', p.x.toFixed(2));
        circle.setAttribute('cy', p.y.toFixed(2));
        circle.setAttribute('r', '3');
        circle.setAttribute('fill', strokeColor);
        svg.appendChild(circle);
    });

    // Axis labels sit just outside the outermost ring, nudged away from it and anchored
    // so the text grows away from the chart. Each label has its rounded value below it.
    const labelOffsets = [
        { dx: 0, dy: -12 },    // top
        { dx: 14, dy: 14 },    // bottom-right
        { dx: -14, dy: 14 }    // bottom-left
    ];
    const labelAnchors = ['middle', 'start', 'end'];

    labels.forEach((label, i) => {
        const p = getPoint(i, maxRadius);
        const text = document.createElementNS(ns, 'text');
        text.setAttribute('x', (p.x + labelOffsets[i].dx).toFixed(2));
        text.setAttribute('y', (p.y + labelOffsets[i].dy).toFixed(2));
        text.setAttribute('text-anchor', labelAnchors[i]);
        text.setAttribute('font-family', 'Manrope, sans-serif');
        text.setAttribute('font-size', '9');
        text.setAttribute('font-weight', '600');
        text.setAttribute('fill', textSecondary);
        text.textContent = label;

        const valText = document.createElementNS(ns, 'text');
        valText.setAttribute('x', (p.x + labelOffsets[i].dx).toFixed(2));
        valText.setAttribute('y', (p.y + labelOffsets[i].dy + 10).toFixed(2));
        valText.setAttribute('text-anchor', labelAnchors[i]);
        valText.setAttribute('font-family', 'Manrope, sans-serif');
        valText.setAttribute('font-size', '8');
        valText.setAttribute('font-weight', '400');
        valText.setAttribute('fill', textSecondary);
        valText.setAttribute('opacity', '0.7');
        valText.textContent = Math.round(values[i]);

        svg.appendChild(text);
        svg.appendChild(valText);
    });

    container.appendChild(svg);
}


/* -------------------------------------------------------------------------- */
/* Initialization                                                             */
/* -------------------------------------------------------------------------- */

/**
 * Sets up the popup each time it opens.
 *
 * Restores the settings, finds the active tab, wires the event handlers and checks the
 * backend connection. Then it picks the first screen, in this order of priority:
 *   1. a cached result for the tab's URL;
 *   2. the initial screen, if the stored state belongs to another URL (it is cleared);
 *   3. the analyzing screen, if an analysis is still running (polling resumes);
 *   4. the result of a completed analysis kept in the tab state;
 *   5. otherwise the initial screen.
 *
 * @returns {Promise<void>}
 */
async function init() {
    console.log('[VERITAS Popup] Initializing...');

    const storage = await chrome.storage.local.get(['appLanguage', 'highlightsEnabled']);
    if (storage.appLanguage) {
        currentLanguage = storage.appLanguage;
        if (el.languageSelect) el.languageSelect.value = currentLanguage;
    }
    if (el.highlightsToggle) {
        el.highlightsToggle.checked = storage.highlightsEnabled !== false;
    }
    applyTranslations();

    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab) {
        currentTabId = tab.id;
        currentTabUrl = tab.url;
    }

    el.analyzeBtn?.addEventListener('click', startAnalysis);
    el.reanalyzeBtn?.addEventListener('click', startAnalysis);
    el.retryBtn?.addEventListener('click', startAnalysis);
    el.toggleDetails?.addEventListener('click', toggleDetailsPanel);
    el.resetBtn?.addEventListener('click', forceResetState);
    
    el.settingsBtn?.addEventListener('click', () => showState('settings'));
    // Reloading re-runs init(), which picks the right screen again from stored data.
    el.backToAnalysisBtn?.addEventListener('click', () => {
        window.location.reload();
    });
    // The popup switches language at once; the backend uses the new language from the
    // next analysis, when background.js reads `appLanguage`.
    el.languageSelect?.addEventListener('change', async (e) => {
        currentLanguage = e.target.value;
        await chrome.storage.local.set({ appLanguage: currentLanguage });
        applyTranslations();
    });

    el.highlightsToggle?.addEventListener('change', async (e) => {
        const enabled = e.target.checked;
        await chrome.storage.local.set({ highlightsEnabled: enabled });
        if (currentTabId) {
            try {
                await chrome.tabs.sendMessage(currentTabId, {
                    action: 'toggleHighlights',
                    enabled: enabled
                });
            } catch (err) {
                // No content script in the tab (e.g. a chrome:// page); the setting is
                // still saved and applies to the next analysis.
                console.log('[VERITAS Popup] Could not toggle highlights:', err.message);
            }
        }
    });

    // parsed_text.html reads the tab's state, or the cached result for the URL.
    document.getElementById('viewParsedTextBtn')?.addEventListener('click', () => {
        const encodedUrl = encodeURIComponent(currentTabUrl || '');
        chrome.tabs.create({ url: `parsed_text.html?tabId=${currentTabId}&articleUrl=${encodedUrl}` });
    });

    el.badgeWarnings?.addEventListener('click', () => jumpToHighlight('warning'));
    el.badgeRisks?.addEventListener('click', () => jumpToHighlight('risk'));
    el.prevHighlight?.addEventListener('click', () => navigateHighlight(-1));
    el.nextHighlight?.addEventListener('click', () => navigateHighlight(1));

    // Not awaited: the connection indicator updates on its own.
    checkConnection();

    const cached = await getCachedResult();
    if (cached) {
        console.log('[VERITAS Popup] Found cached result');
        showResults(cached);
        return;
    }

    const state = await getAnalysisState();

    if (state?.url && currentTabUrl && state.url !== currentTabUrl) {
        console.log('[VERITAS Popup] State URL mismatch, clearing stale state');
        await forceResetState();
        return;
    }

    if (state?.status === 'analyzing') {
        console.log('[VERITAS Popup] Analysis in progress, showing loading');
        showState('analyzing');
        updateProgress(state.step, state.message);
        startPolling();
        return;
    }

    if (state?.status === 'complete' && state.result) {
        console.log('[VERITAS Popup] Found complete result in state');
        showResults(state.result);
        return;
    }

    showState('initial');
}

/**
 * Clears the tab's analysis state and returns to the initial screen.
 *
 * This does not abort a running analysis: performAnalysis() in background.js keeps
 * going and writes its final state when it finishes.
 *
 * @returns {Promise<void>}
 */
async function forceResetState() {
    console.log('[VERITAS Popup] Force resetting state...');
    if (currentTabId) {
        await chrome.runtime.sendMessage({ action: 'CLEAR_STATE', tabId: currentTabId });
    }
    stopPolling();
    stopLoadingStatusCycle();
    showState('initial');
}


/**
 * Applies the current language to every element with a `data-i18n` attribute
 * (Ukrainian is the fallback) and relabels the details toggle for its current state.
 * The element's whole text is replaced, so `data-i18n` elements must contain text only.
 */
function applyTranslations() {
    const dict = translations[currentLanguage] || translations["uk"];
    document.querySelectorAll('[data-i18n]').forEach(element => {
        const key = element.getAttribute('data-i18n');
        if (dict[key]) {
            element.textContent = dict[key];
        }
    });

    if (el.toggleDetails) {
        const isHidden = el.detailsPanel?.classList.contains('hidden');
        el.toggleDetails.textContent = isHidden ? dict["view_breakdown"] : dict["hide_details"];
    }
}


/* -------------------------------------------------------------------------- */
/* Screens and analysis flow                                                  */
/* -------------------------------------------------------------------------- */

/**
 * Shows one screen of the popup and hides the others. The loading messages rotate only
 * while the analyzing screen is visible.
 *
 * @param {'initial'|'analyzing'|'results'|'error'|'settings'} stateName - Screen to show.
 */
function showState(stateName) {
    el.stateInitial?.classList.add('hidden');
    el.stateAnalyzing?.classList.add('hidden');
    el.stateResults?.classList.add('hidden');
    el.stateError?.classList.add('hidden');
    el.stateSettings?.classList.add('hidden');

    switch (stateName) {
        case 'initial':
            el.stateInitial?.classList.remove('hidden');
            stopLoadingStatusCycle();
            break;
        case 'analyzing':
            el.stateAnalyzing?.classList.remove('hidden');
            startLoadingStatusCycle();
            break;
        case 'results':
            el.stateResults?.classList.remove('hidden');
            stopLoadingStatusCycle();
            break;
        case 'error':
            el.stateError?.classList.remove('hidden');
            stopLoadingStatusCycle();
            break;
        case 'settings':
            el.stateSettings?.classList.remove('hidden');
            stopLoadingStatusCycle();
            break;
    }
}

/**
 * Updates the three progress dots: dots up to `step` are active, earlier ones done.
 *
 * @param {number} step - Current step: 1 = extracting, 2 = waiting for the backend,
 *     3 = done.
 * @param {string} [message] - Progress text from the state. Currently unused: the status
 *     line shows the rotating loading messages instead.
 */
function updateProgress(step, message) {
    el.dot1?.classList.toggle('active', step >= 1);
    el.dot1?.classList.toggle('done', step > 1);
    el.dot2?.classList.toggle('active', step >= 2);
    el.dot2?.classList.toggle('done', step > 2);
    el.dot3?.classList.toggle('active', step >= 3);
}


/**
 * Asks background.js for a cached result for the active tab's URL.
 *
 * @returns {Promise<AnalysisResponse|null>} A result younger than one hour, or `null`.
 */
async function getCachedResult() {
    if (!currentTabUrl) return null;

    return new Promise(resolve => {
        chrome.runtime.sendMessage(
            { action: 'GET_CACHED', url: currentTabUrl },
            response => resolve(response?.result || null)
        );
    });
}

/**
 * Asks background.js for the analysis state of the active tab.
 *
 * @returns {Promise<AnalysisState|null>} The state, or `null` if there is none.
 */
async function getAnalysisState() {
    if (!currentTabId) return null;

    return new Promise(resolve => {
        chrome.runtime.sendMessage(
            { action: 'GET_STATE', tabId: currentTabId },
            response => resolve(response?.state || null)
        );
    });
}

/**
 * Starts a new analysis of the active tab and switches to the analyzing screen.
 *
 * @returns {Promise<void>}
 */
async function startAnalysis() {
    if (!currentTabId || !currentTabUrl) {
        showError('No active tab found');
        return;
    }

    console.log('[VERITAS Popup] Starting analysis...');
    showState('analyzing');
    updateProgress(1, 'Extracting content...');

    // Clear the previous run first so that polling cannot pick up its stale result.
    await chrome.runtime.sendMessage({ action: 'CLEAR_STATE', tabId: currentTabId });

    // Not awaited: background.js answers at once and reports progress via the state.
    chrome.runtime.sendMessage({
        action: 'START_ANALYSIS',
        tabId: currentTabId,
        tabUrl: currentTabUrl
    });

    startPolling();
}

/**
 * Polls the tab's analysis state every 500 ms and moves to the results or error screen
 * when the run ends. Replaces any polling loop that is already running.
 */
function startPolling() {
    if (pollInterval) clearInterval(pollInterval);

    pollInterval = setInterval(async () => {
        const state = await getAnalysisState();

        // No state yet: background.js has not written the first one.
        if (!state) return;

        if (state.status === 'analyzing') {
            updateProgress(state.step, state.message);
        } else if (state.status === 'complete') {
            stopPolling();
            showResults(state.result);
        } else if (state.status === 'error') {
            stopPolling();
            showError(state.message);
        }
    }, 500);
}

/** Stops the polling loop. Safe to call when it is not running. */
function stopPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
        pollInterval = null;
    }
}


/* -------------------------------------------------------------------------- */
/* Results                                                                    */
/* -------------------------------------------------------------------------- */

/**
 * Renders an analysis result: score ring, criterion scores, radar chart, explainer and
 * highlight navigator. The details panel starts collapsed.
 *
 * @param {AnalysisResponse} result - Backend response to display.
 */
function showResults(result) {
    showState('results');

    const score = result.trust_score;

    el.heroScore?.classList.remove('score-high', 'score-mid', 'score-low');
    el.heroScore?.classList.add(getScoreClass(score));

    animateScoreRing(score);

    const c = result.criteria || {};
    setMetric(el.metricAccuracy, c.credibility);
    setMetric(el.metricSource, c.transparency);
    setMetric(el.metricObjectivity, c.objectivity);

    drawRadarChart({
        accuracy: c.credibility || 0,
        authority: c.transparency || 0,
        objectivity: c.objectivity || 0
    });

    // textContent, not innerHTML: the explainer is model-generated text.
    if (el.explainerText && result.explainer) {
        el.explainerText.textContent = result.explainer;
    }

    const highlights = result.highlights || [];
    currentHighlights = highlights;
    currentHighlightIndex = 0;
    updateHighlightNavigator(highlights);

    el.detailsPanel?.classList.add('hidden');
    const dict = translations[currentLanguage] || translations["uk"];
    if (el.toggleDetails) el.toggleDetails.textContent = dict["view_breakdown"];
}

/**
 * Shows a criterion score rounded to an integer and colored by its band.
 *
 * @param {?HTMLElement} element - Target element.
 * @param {number|undefined} value - Score, 0-100; left untouched when missing.
 */
function setMetric(element, value) {
    if (!element || value === undefined) return;
    element.textContent = value.toFixed(0);
    element.classList.remove('score-high', 'score-mid', 'score-low');
    element.classList.add(getScoreClass(value));
}

/**
 * Maps a score to its color band. The thresholds (70 and 40) are shared with
 * `scoreTone()` in veritas-landing/src/lib/scoring.ts.
 *
 * @param {number} score - Score, 0-100.
 * @returns {'score-high'|'score-mid'|'score-low'} CSS class defined in styles.css.
 */
function getScoreClass(score) {
    if (score >= 70) return 'score-high';
    if (score >= 40) return 'score-mid';
    return 'score-low';
}

/** Expands or collapses the details panel and updates the toggle's label. */
function toggleDetailsPanel() {
    // classList.toggle() returns true when the class is now present, i.e. hidden.
    const isHidden = el.detailsPanel?.classList.toggle('hidden');
    const dict = translations[currentLanguage] || translations["uk"];
    if (el.toggleDetails) {
        el.toggleDetails.textContent = isHidden ? dict["view_breakdown"] : dict["hide_details"];
    }
}

/**
 * Shows the error screen and stops polling.
 *
 * @param {string} [message] - Error to display; a generic one is used when empty.
 */
function showError(message) {
    showState('error');
    if (el.errorText) el.errorText.textContent = message || 'An error occurred';
    stopPolling();
}


/* -------------------------------------------------------------------------- */
/* Highlight navigator                                                        */
/* -------------------------------------------------------------------------- */

/*
 * Navigator indices refer to currentHighlights, i.e. the API order. The content script
 * resolves them against the highlight spans in document order, so both orders must
 * agree for the navigator to land on the intended paragraph.
 */

/**
 * Shows the per-severity counts as badges, hiding badges with a count of zero and the
 * whole navigator when there is nothing to show. The previous/next controls stay hidden
 * until the user picks a badge.
 *
 * @param {Highlight[]} highlights - Highlights of the result on screen.
 */
function updateHighlightNavigator(highlights) {
    if (!highlights || highlights.length === 0) {
        el.highlightNavigator?.classList.add('hidden');
        return;
    }

    const warnings = highlights.filter(h => h.severity === 'warning').length;
    const risks = highlights.filter(h => h.severity === 'risk').length;

    if (el.warningCount) el.warningCount.textContent = warnings;
    if (el.badgeWarnings) el.badgeWarnings.style.display = warnings > 0 ? '' : 'none';
    if (el.riskCount) el.riskCount.textContent = risks;
    if (el.badgeRisks) el.badgeRisks.style.display = risks > 0 ? '' : 'none';

    if (warnings === 0 && risks === 0) {
        el.highlightNavigator?.classList.add('hidden');
    } else {
        el.highlightNavigator?.classList.remove('hidden');
    }
    el.navControls?.classList.add('hidden');
}

/**
 * Scrolls the page to the first highlight of a severity and reveals the
 * previous/next controls.
 *
 * @param {'warning'|'risk'} severity - Severity of the clicked badge.
 */
function jumpToHighlight(severity) {
    const filtered = currentHighlights.filter(h => h.severity === severity);
    if (filtered.length === 0) return;

    const targetHighlight = filtered[0];
    currentHighlightIndex = currentHighlights.indexOf(targetHighlight);

    scrollToHighlightInPage(currentHighlightIndex);
    showNavControls();
}

/**
 * Moves to the previous or next highlight, wrapping around at both ends.
 *
 * @param {-1|1} direction - `-1` for previous, `1` for next.
 */
function navigateHighlight(direction) {
    if (currentHighlights.length === 0) return;

    currentHighlightIndex += direction;
    if (currentHighlightIndex < 0) currentHighlightIndex = currentHighlights.length - 1;
    if (currentHighlightIndex >= currentHighlights.length) currentHighlightIndex = 0;

    scrollToHighlightInPage(currentHighlightIndex);
    updateNavPosition();
}

/** Reveals the previous/next controls with the current position. */
function showNavControls() {
    el.navControls?.classList.remove('hidden');
    updateNavPosition();
}

/** Updates the "n of N" position label of the navigator. */
function updateNavPosition() {
    if (el.navPosition) {
        el.navPosition.textContent = `${currentHighlightIndex + 1} of ${currentHighlights.length}`;
    }
}

/**
 * Asks the content script of the active tab to scroll to a highlight.
 *
 * @param {number} index - Highlight index, passed on as is.
 */
function scrollToHighlightInPage(index) {
    if (!currentTabId) return;

    chrome.tabs.sendMessage(currentTabId, {
        action: 'scrollToHighlight',
        index: index
    }, (response) => {
        // Reading lastError marks it as handled, so Chrome does not log an "Unchecked
        // runtime.lastError" warning when the tab has no content script.
        if (chrome.runtime.lastError) {
            console.log('[VERITAS Popup] Could not scroll to highlight:', chrome.runtime.lastError.message);
        }
    });
}


/* -------------------------------------------------------------------------- */
/* Backend connection                                                         */
/* -------------------------------------------------------------------------- */

/**
 * Checks the backend's `GET /health` endpoint and updates the connection indicator in
 * the footer. Any failure, including a non-2xx status, shows "Offline".
 *
 * @returns {Promise<void>}
 */
async function checkConnection() {
    try {
        const response = await fetch(`${VERITAS_API_BASE_URL}/health`);
        if (response.ok) {
            el.connectionDot?.classList.add('connected');
            if (el.connectionText) el.connectionText.textContent = 'Connected';
        } else {
            throw new Error('Server error');
        }
    } catch (e) {
        el.connectionDot?.classList.add('disconnected');
        if (el.connectionText) el.connectionText.textContent = 'Offline';
    }
}



document.addEventListener('DOMContentLoaded', init);