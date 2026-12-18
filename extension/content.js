/**
 * @file Content script: extracts the article from the page and renders highlights on it.
 *
 * The manifest injects it, after Readability.js, into every page. background.js also
 * injects it on demand into tabs that were open before the extension was loaded, so it
 * may run twice in the same page; the load guard below makes the second run a no-op.
 *
 * Paragraph IDs are the contract with the backend. Before extraction every text block of
 * the live page gets a `data-veritas-id` attribute. The attribute is copied by the DOM
 * clone that Readability works on, sent to the backend with each paragraph, and returned
 * as `paragraph_id` on every highlight, so a highlight maps to the exact element on the
 * page without any fuzzy text matching.
 *
 * Messages handled (`chrome.runtime.onMessage`, by `request.action`):
 *   - `ping`               -> `{pong: true}`; liveness check before injection;
 *   - `extractContent`     -> {@link ExtractionResult};
 *   - `applyHighlights`    `{highlights}` -> `{applied}`;
 *   - `removeHighlights`   -> `{removed}` (number of spans removed);
 *   - `scrollToHighlight`  `{index}` -> `{success}`;
 *   - `getHighlightCounts` -> `{warnings, risks, total}`;
 *   - `toggleHighlights`   `{enabled}` -> `{applied}` or `{removed: true}`.
 * Unknown actions and handler exceptions are answered with `{error}`.
 *
 * The `Highlight` type is documented in background.js.
 */

/**
 * One article paragraph, as sent to the backend (`ParagraphModel` in
 * backend/app/models/schemas.py).
 *
 * @typedef {Object} Paragraph
 * @property {number} id - Value of the element's `data-veritas-id` attribute.
 * @property {string} text - Plain text of the paragraph.
 */

/**
 * Article data sent to `POST /analyze`; background.js adds the `language` field.
 *
 * @typedef {Object} ExtractedArticle
 * @property {string} url - URL of the page.
 * @property {string} title - Article title found by Readability, or the document title.
 * @property {string} html_content - Cleaned article HTML (the whole body in fallback mode).
 * @property {Paragraph[]} paragraphs - Tagged paragraphs in document order.
 */

/**
 * Answer to the `extractContent` message.
 *
 * @typedef {{success: true, data: ExtractedArticle} | {success: false, error: string}}
 *     ExtractionResult
 */

// Both injection paths share the extension's isolated world, so a second copy of this
// script sees the flag set by the first one.
if (window.__VERITAS_LOADED__) {
    console.log('[VERITAS] Script already loaded, skipping.');
} else {
    window.__VERITAS_LOADED__ = true;


    // Article extraction

    /**
     * Last `data-veritas-id` handed out. Never reset, so every extraction tags the page
     * with fresh, increasing IDs.
     * @type {number}
     */
    let veritasParagraphCounter = 0;

    /**
     * Tags the text blocks of the live page with a `data-veritas-id` attribute.
     *
     * Every `<p>` is a candidate, other block elements only when they have no child
     * elements. Restricting the rest to leaf blocks keeps tagged elements from nesting in
     * typical markup. Blocks with 30 characters of visible text or fewer (bylines,
     * captions, buttons) are skipped.
     *
     * Runs on the live document, not on a clone, so that highlights can later find the
     * same elements on the page.
     */
    function assignObjectIdsToOriginalDOM() {
        const blocks = document.body.querySelectorAll('p, h1, h2, h3, h4, h5, h6, li, blockquote, div');
        blocks.forEach(block => {
            if (block.children.length === 0 || block.tagName.toLowerCase() === 'p') {
                const text = block.innerText || block.textContent;
                if (text && text.trim().length > 30) {
                    veritasParagraphCounter++;
                    block.setAttribute('data-veritas-id', veritasParagraphCounter);
                }
            }
        });
        console.log(`[VERITAS] Assigned IDs to ${veritasParagraphCounter} DOM elements.`);
    }

    /**
     * Removes page furniture that Readability tends to keep: navigation, sidebars,
     * related-article lists, widgets, comments, ads, social and subscription blocks, and
     * iframes. Without this step their text leaks into the extracted paragraphs.
     *
     * Must only be called on a clone: it deletes elements from the document it receives.
     *
     * @param {Document} doc - Cloned document to clean in place.
     * @returns {Document} The same document, for chaining.
     */
    function preCleanDOM(doc) {
        // Substring selectors (`[class*="..."]`) catch the many class-name variants
        // used by news sites at the cost of an occasional false positive.
        const noiseSelectors = [
            'aside', 'footer', 'nav', '.sidebar', '#sidebar',
            '.read-more', '.related-news', '.similar-articles', '.see-also',
            '.recommended', '.widget', '[class*="widget"]', '[id*="widget"]',
            '.comments', '#comments', '.advertisement', '.banner',
            '[class*="lun"]', '[id*="lun"]', // LUN news-aggregator widgets (lun.ua)
            '[class*="telegram"]', '.social-share', '.subscribe',
            '.read-also', '[class*="read-also"]', '[class*="recommended"]', '[id*="recommended"]', 
            '.news-read', '.news-read-more', '.news-video', 'iframe', '[class*="banner"]', '[class*="teaser"]'
        ];

        noiseSelectors.forEach(selector => {
            try {
                const elements = doc.querySelectorAll(selector);
                elements.forEach(el => el.remove());
            } catch (e) {
                // A selector the engine rejects must not abort the rest of the cleanup.
            }
        });
        
        return doc;
    }


    /**
     * Extracts the article of the current page as indexed paragraphs.
     *
     * Primary path: tag the live page, run Readability on a cleaned clone and keep the
     * tagged blocks that survive in its output (more than 20 characters each).
     * Fallback, when Readability is missing, fails or keeps no tagged block: send every
     * tagged block of the live page (more than 30 characters, whitespace collapsed),
     * which is noisier but still lets the analysis run.
     *
     * @returns {ExtractionResult} The article, or the error of the primary path when
     *     the fallback finds nothing either.
     */
    function extractArticleData() {
        console.log('[VERITAS] Extracting from', window.location.hostname);

        try {
            if (typeof Readability === 'undefined') {
                throw new Error('Readability.js not loaded');
            }

            assignObjectIdsToOriginalDOM();

            // Readability mutates the document it parses, so it works on a deep clone and
            // the page the user sees stays untouched. The clone keeps the ID attributes.
            let clonedDoc = document.cloneNode(true);

            clonedDoc = preCleanDOM(clonedDoc);

            const reader = new Readability(clonedDoc);
            const article = reader.parse();

            if (!article || !article.content) {
                throw new Error('Readability returned null or empty content');
            }

            // Parse Readability's HTML in a detached element to collect the tagged blocks
            // that made it into the article.
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = article.content;
            
            const paragraphs = [];
            const taggedNodes = tempDiv.querySelectorAll('[data-veritas-id]');
            
            taggedNodes.forEach(node => {
                const text = node.textContent.trim();
                if (text.length > 20) {
                    paragraphs.push({
                        id: parseInt(node.getAttribute('data-veritas-id'), 10),
                        text: text
                    });
                }
            });

            if (paragraphs.length === 0) {
                throw new Error('Readability preserved no tagged paragraphs. Text length was: ' + (article.textContent || '').length);
            }

            console.log(`[VERITAS] Successfully extracted ${paragraphs.length} structured paragraphs.`);

            return {
                success: true,
                data: {
                    url: window.location.href,
                    title: article.title || document.title,
                    html_content: article.content, // Cleaned article HTML, links included
                    paragraphs: paragraphs        // IDs come back as highlight.paragraph_id
                }
            };
        } catch (e) {
            console.error('[VERITAS] Extraction error:', e.message);
            // Fallback: use the tagged blocks of the live page directly.
            const fallbackParagraphs = [];
            document.body.querySelectorAll('[data-veritas-id]').forEach(node => {
                const text = node.innerText || node.textContent;
                if (text && text.trim().length > 30) {
                    fallbackParagraphs.push({
                        id: parseInt(node.getAttribute('data-veritas-id'), 10),
                        text: text.trim().replace(/\s+/g, ' ')
                    });
                }
            });

            if (fallbackParagraphs.length > 0) {
                console.warn(`[VERITAS] Fallback extraction yielded ${fallbackParagraphs.length} paragraphs.`);
                return {
                    success: true,
                    data: {
                        url: window.location.href,
                        title: document.title,
                        html_content: document.body.innerHTML,
                        paragraphs: fallbackParagraphs
                    }
                };
            }

            return { success: false, error: e.message };
        }
    }


    // Highlights

    /**
     * Highlights the paragraphs flagged by the backend.
     *
     * Each target element (found by its `data-veritas-id`) gets its content wrapped in a
     * `<span class="veritas-highlight">`. The children are moved, not copied, so the
     * page's own references and event listeners keep working. The span stores the
     * highlight in `data-*` attributes for the tooltip, and `data-veritas-index` holds the
     * highlight's position in `highlights`: the popup navigator and the click handler
     * address highlights by that index. Colors are inline `!important` declarations so
     * that the page's CSS cannot override them.
     *
     * Idempotent: highlights already on the page are removed first, so applying a list
     * again (a repeated analysis, toggling highlights back on) replaces them instead of
     * nesting new spans inside the old ones.
     *
     * @param {Highlight[]} highlights - Highlights from the backend response.
     * @returns {{applied: number}} Number of highlights whose paragraph was found.
     */
    function applyHighlights(highlights) {
        removeHighlights();

        if (!highlights || highlights.length === 0) {
            console.log('[VERITAS] No highlights');
            return { applied: 0 };
        }

        console.log('[VERITAS] Applying', highlights.length, 'highlights via ID mapping');
        let applied = 0;

        highlights.forEach((h, index) => {
            // Paragraph IDs are integers; anything else cannot match a tagged element and
            // must not reach the attribute selector below.
            const paragraphId = Number(h.paragraph_id);
            if (h.paragraph_id === null || !Number.isInteger(paragraphId)) {
                console.warn('[VERITAS] Highlight without a valid paragraph_id:', h);
                return;
            }

            const targetElement = document.body.querySelector(`[data-veritas-id="${paragraphId}"]`);
            
            if (targetElement) {
                console.log(`[VERITAS] Found target for ID ${paragraphId}. Wrapping.`);
                
                try {
                    const severity = normalizeSeverity(h.severity);
                    const span = document.createElement('span');
                    span.className = `veritas-highlight veritas-${severity}`;
                    span.dataset.veritasIndex = String(index);
                    span.dataset.reason = h.reason || 'Ця ділянка тексту містить маніпуляції.';
                    span.dataset.category = h.category || '';
                    span.dataset.severity = severity;
                    span.title = `VERITAS: ${h.category || h.reason || severity}`;

                    // Red for `risk`, yellow for `warning`; black text stays readable on
                    // both, whatever the page's own text color is.
                    if (severity === 'risk') {
                        span.style.cssText = 'background-color: #ff8a80 !important; color: black !important; padding: 2px 4px !important; border-radius: 3px !important; display: inline-block;';
                    } else {
                        span.style.cssText = 'background-color: #fff176 !important; color: black !important; padding: 2px 4px !important; border-radius: 3px !important; display: inline-block;';
                    }

                    span.style.cursor = 'pointer';
                    // A named listener: adding it to the same span twice is a no-op.
                    span.addEventListener('click', onHighlightClick);

                    while (targetElement.firstChild) {
                        span.appendChild(targetElement.firstChild);
                    }
                    targetElement.appendChild(span);
                    applied++;
                } catch (e) {
                    console.error('[VERITAS] Failed to apply highlight to ID', paragraphId, e);
                }
            } else {
                console.warn(`[VERITAS] Could not find element with ID ${paragraphId} in DOM.`);
            }
        });

        console.log('[VERITAS] Applied', applied, '/', highlights.length);
        return { applied };
    }

    /**
     * Maps a backend severity to one of the two supported values, so that it is safe to
     * use in class names and markup whatever the backend sends.
     *
     * @param {*} severity - Severity of a highlight.
     * @returns {'warning'|'risk'} `risk` for "risk", `warning` for anything else.
     */
    function normalizeSeverity(severity) {
        return severity === 'risk' ? 'risk' : 'warning';
    }

    /**
     * Removes all highlights by unwrapping their spans (the original children are moved
     * back into place) and closes the tooltip.
     *
     * @returns {{removed: number}} Number of spans removed.
     */
    function removeHighlights() {
        const spans = document.querySelectorAll('.veritas-highlight');
        spans.forEach(span => {
            const parent = span.parentNode;
            while (span.firstChild) parent.insertBefore(span.firstChild, span);
            parent.removeChild(span);
        });
        removeTooltip();
        console.log('[VERITAS] Removed', spans.length, 'highlights');
        return { removed: spans.length };
    }


    // Tooltip

    /**
     * Adds the tooltip stylesheet to the page, once.
     *
     * The rules live in the host page, so every declaration is `!important` and the
     * tooltip uses the maximum z-index (2147483647, the largest 32-bit signed integer)
     * to stay above the page's own layers. Colors follow the popup palette (see
     * styles.css). The web fonts are optional: a page whose Content Security Policy
     * blocks Google Fonts falls back to the generic families.
     */
    function injectTooltipStyles() {
        if (document.getElementById('veritas-tooltip-styles')) return;

        const style = document.createElement('style');
        style.id = 'veritas-tooltip-styles';
        style.textContent = `
            @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;800&family=Playfair+Display:ital,wght@1,500;1,700&display=swap');
            
            .veritas-tooltip {
                position: absolute !important;
                z-index: 2147483647 !important;
                max-width: 280px !important;
                background: #EFE9E1 !important;
                border: 1px solid #8D6E63 !important;
                border-radius: 12px !important;
                box-shadow: 0 4px 20px rgba(62, 39, 35, 0.15) !important;
                font-family: 'Manrope', sans-serif !important;
                padding: 0 !important;
                animation: veritas-fadeIn 0.2s ease !important;
            }
            
            .veritas-tooltip__header {
                padding: 12px 16px !important;
                border-bottom: 1px solid #8D6E63 !important;
                display: flex !important;
                align-items: center !important;
                gap: 8px !important;
            }
            
            .veritas-tooltip__title {
                font-family: 'Playfair Display', serif !important;
                font-size: 15px !important;
                font-weight: 700 !important;
                font-style: italic !important;
                margin: 0 !important;
                line-height: 1.3 !important;
            }
            
            .veritas-tooltip__title--warning {
                color: #7A5321 !important;
                background: rgba(197, 137, 64, 0.15) !important;
                padding: 4px 8px !important;
                border-radius: 4px !important;
            }
            
            .veritas-tooltip__title--risk {
                color: #631F18 !important;
                background: rgba(141, 45, 36, 0.15) !important;
                padding: 4px 8px !important;
                border-radius: 4px !important;
            }
            
            .veritas-tooltip__body {
                padding: 12px 16px !important;
            }
            
            .veritas-tooltip__explanation {
                font-size: 13px !important;
                color: #3E2723 !important;
                line-height: 1.5 !important;
                margin: 0 0 12px 0 !important;
            }
            
            .veritas-tooltip__footer {
                padding: 8px 16px 12px !important;
                display: flex !important;
                justify-content: flex-end !important;
            }
            
            .veritas-tooltip__btn {
                padding: 6px 12px !important;
                font-size: 12px !important;
                font-family: 'Manrope', sans-serif !important;
                border: 1px solid #8D6E63 !important;
                border-radius: 6px !important;
                background: transparent !important;
                color: #795548 !important;
                cursor: pointer !important;
                transition: all 0.2s ease !important;
            }
            
            .veritas-tooltip__btn:hover {
                background: #3E2723 !important;
                color: #EFE9E1 !important;
                border-color: #3E2723 !important;
            }
            
            .veritas-tooltip__arrow {
                position: absolute !important;
                width: 12px !important;
                height: 12px !important;
                background: #EFE9E1 !important;
                border: 1px solid #8D6E63 !important;
                transform: rotate(45deg) !important;
            }
            
            .veritas-tooltip__arrow--top {
                bottom: -7px !important;
                border-top: none !important;
                border-left: none !important;
            }
            
            .veritas-tooltip__arrow--bottom {
                top: -7px !important;
                border-bottom: none !important;
                border-right: none !important;
            }
            
            @keyframes veritas-fadeIn {
                from { opacity: 0; transform: translateY(4px); }
                to { opacity: 1; transform: translateY(0); }
            }
            
            @keyframes veritas-pulse {
                0%, 100% { box-shadow: 0 0 0 0 rgba(197, 137, 64, 0.4); }
                50% { box-shadow: 0 0 0 8px rgba(197, 137, 64, 0); }
            }
            
            .veritas-highlight--pulse {
                animation: veritas-pulse 0.6s ease 2 !important;
            }
        `;
        document.head.appendChild(style);
    }

    /**
     * Escapes text for safe insertion as HTML element content by letting the browser
     * serialize a text node.
     *
     * Escapes `&`, `<` and `>` but not quotes, so the result must not be placed inside
     * an attribute value.
     *
     * @param {string} str - Untrusted text, e.g. a reason generated by the backend.
     * @returns {string} HTML-escaped text.
     */
    function escapeHTML(str) {
        const div = document.createElement('div');
        div.appendChild(document.createTextNode(str));
        return div.innerHTML;
    }

    /**
     * Opens the explanation tooltip for a highlight next to its span, replacing any
     * tooltip that is already open.
     *
     * The text comes from the span's `data-*` attributes first, then from the highlight
     * object, then from generic English defaults.
     *
     * @param {Highlight} highlight - The highlight the span belongs to.
     * @param {HTMLElement} targetElement - The clicked `.veritas-highlight` span.
     */
    function createTooltip(highlight, targetElement) {
        removeTooltip();
        injectTooltipStyles();

        const reason = targetElement.dataset.reason || highlight.reason || 'This content has been flagged for review.';
        const category = targetElement.dataset.category || highlight.category || '';
        const severity = normalizeSeverity(targetElement.dataset.severity || highlight.severity);
        const title = category || (severity === 'risk' ? 'Manipulative Claim' : 'Unverified Claim');

        const tooltip = document.createElement('div');
        tooltip.className = 'veritas-tooltip';
        tooltip.id = 'veritas-active-tooltip';

        // Title and reason are escaped; `severity` is normalized to 'warning' | 'risk'.
        tooltip.innerHTML = `
            <div class="veritas-tooltip__header">
                <span class="veritas-tooltip__title veritas-tooltip__title--${severity}">${escapeHTML(title)}</span>
            </div>
            <div class="veritas-tooltip__body">
                <p class="veritas-tooltip__explanation">${escapeHTML(reason)}</p>
            </div>
            <div class="veritas-tooltip__footer">
                <button class="veritas-tooltip__btn" id="veritas-dismiss-btn">Dismiss</button>
            </div>
            <div class="veritas-tooltip__arrow"></div>
        `;

        document.body.appendChild(tooltip);
        positionTooltip(tooltip, targetElement);

        tooltip.querySelector('#veritas-dismiss-btn').addEventListener('click', (e) => {
            e.stopPropagation();
            removeTooltip();
        });

        // Register the outside-click handler after a short delay (100 ms) so the click
        // that opened the tooltip cannot close it straight away.
        setTimeout(() => {
            document.addEventListener('click', handleOutsideClick);
        }, 100);
    }

    /**
     * Positions the tooltip in page coordinates, centered on the target.
     *
     * The tooltip is kept 10 px inside the viewport horizontally. It goes above the
     * target when there is room for it (plus 20 px) or more room above than below, and
     * below otherwise; the arrow is flipped and moved to point at the target's center.
     *
     * @param {HTMLElement} tooltip - The tooltip, already attached so it can be measured.
     * @param {HTMLElement} target - The highlight span to point at.
     */
    function positionTooltip(tooltip, target) {
        const targetRect = target.getBoundingClientRect();
        const tooltipRect = tooltip.getBoundingClientRect();
        const arrow = tooltip.querySelector('.veritas-tooltip__arrow');

        const scrollX = window.scrollX;
        const scrollY = window.scrollY;

        let left = targetRect.left + scrollX + (targetRect.width / 2) - (tooltipRect.width / 2);

        const padding = 10;
        if (left < padding) left = padding;
        if (left + tooltipRect.width > window.innerWidth - padding) {
            left = window.innerWidth - tooltipRect.width - padding;
        }

        const spaceAbove = targetRect.top;
        const spaceBelow = window.innerHeight - targetRect.bottom;

        let top;
        if (spaceAbove > tooltipRect.height + 20 || spaceAbove > spaceBelow) {
            top = targetRect.top + scrollY - tooltipRect.height - 10;
            arrow.className = 'veritas-tooltip__arrow veritas-tooltip__arrow--top';
        } else {
            top = targetRect.bottom + scrollY + 10;
            arrow.className = 'veritas-tooltip__arrow veritas-tooltip__arrow--bottom';
        }

        tooltip.style.left = `${left}px`;
        tooltip.style.top = `${top}px`;

        // 6 px is half the arrow's width; the clamp keeps the arrow off the rounded corners.
        const arrowLeft = targetRect.left + scrollX + (targetRect.width / 2) - left - 6;
        arrow.style.left = `${Math.max(10, Math.min(arrowLeft, tooltipRect.width - 22))}px`;
    }

    /** Closes the open tooltip, if any, and stops listening for outside clicks. */
    function removeTooltip() {
        const existing = document.getElementById('veritas-active-tooltip');
        if (existing) existing.remove();
        document.removeEventListener('click', handleOutsideClick);
    }

    /**
     * Closes the tooltip on a click outside it. Clicks on another highlight are ignored
     * here because that highlight opens its own tooltip.
     *
     * @param {MouseEvent} e - Click event captured on the document.
     */
    function handleOutsideClick(e) {
        const tooltip = document.getElementById('veritas-active-tooltip');
        if (tooltip && !tooltip.contains(e.target) && !e.target.classList.contains('veritas-highlight')) {
            removeTooltip();
        }
    }

    /**
     * Opens the tooltip of a clicked highlight span.
     *
     * The span's `data-veritas-index` points into `window.__VERITAS_HIGHLIGHTS__`. The
     * click is consumed, so a highlighted paragraph inside a link does not navigate and
     * the page's own click handlers on ancestors do not run.
     *
     * @param {MouseEvent} event - Click on a `.veritas-highlight` span.
     */
    function onHighlightClick(event) {
        event.preventDefault();
        event.stopPropagation();

        const span = event.currentTarget;
        const highlights = window.__VERITAS_HIGHLIGHTS__ || [];
        const highlight = highlights[Number(span.dataset.veritasIndex)];
        if (highlight) {
            createTooltip(highlight, span);
        }
    }

    /**
     * Scrolls a highlight into the middle of the viewport and pulses it briefly.
     *
     * @param {number} index - Position of the highlight in the list last passed to
     *     {@link applyHighlights}, i.e. in the order of the backend response.
     * @returns {boolean} `false` when that highlight is not on the page (unknown index,
     *     paragraph not found, or highlights switched off).
     */
    function scrollToHighlight(index) {
        const target = document.querySelector(
            `.veritas-highlight[data-veritas-index="${Number(index)}"]`
        );
        if (!target) return false;

        target.scrollIntoView({ behavior: 'smooth', block: 'center' });

        // The pulse animation runs twice for 0.6 s; remove the class after it ends so the
        // next jump to the same span can play it again.
        target.classList.add('veritas-highlight--pulse');
        setTimeout(() => {
            target.classList.remove('veritas-highlight--pulse');
        }, 1500);

        return true;
    }

    /**
     * Counts the most recently received highlights by severity.
     *
     * @returns {{warnings: number, risks: number, total: number}} Counts based on the
     *     stored list, including highlights whose paragraph was not found on the page.
     */
    function getHighlightCounts() {
        const highlights = window.__VERITAS_HIGHLIGHTS__ || [];
        return {
            warnings: highlights.filter(h => h.severity === 'warning').length,
            risks: highlights.filter(h => h.severity === 'risk').length,
            total: highlights.length
        };
    }


    // Message handling

    /*
     * Dispatches the messages listed in the file header. `window.__VERITAS_HIGHLIGHTS__`
     * keeps the last list received through `applyHighlights` so the highlights can be
     * re-applied when the user switches them back on.
     */
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        console.log('[VERITAS] Message:', request.action);

        try {
            switch (request.action) {
                case 'ping':
                    sendResponse({ pong: true });
                    break;
                case 'extractContent':
                    sendResponse(extractArticleData());
                    break;
                case 'applyHighlights': {
                    console.log('[VERITAS] Received highlights:', request.highlights);
                    window.__VERITAS_HIGHLIGHTS__ = request.highlights || [];
                    const result = applyHighlights(request.highlights);
                    injectTooltipStyles();
                    sendResponse(result);
                    break;
                }
                case 'removeHighlights':
                    window.__VERITAS_HIGHLIGHTS__ = [];
                    sendResponse(removeHighlights());
                    break;
                case 'scrollToHighlight': {
                    const scrolled = scrollToHighlight(request.index);
                    sendResponse({ success: scrolled });
                    break;
                }
                case 'getHighlightCounts':
                    sendResponse(getHighlightCounts());
                    break;
                case 'toggleHighlights':
                    if (request.enabled) {
                        const stored = window.__VERITAS_HIGHLIGHTS__ || [];
                        if (stored.length > 0) {
                            const toggleResult = applyHighlights(stored);
                            injectTooltipStyles();
                            sendResponse(toggleResult);
                        } else {
                            sendResponse({ applied: 0 });
                        }
                    } else {
                        // Unlike the `removeHighlights` message, keep the stored list so
                        // the highlights can be re-applied later.
                        removeHighlights();
                        sendResponse({ removed: true });
                    }
                    break;
                default:
                    sendResponse({ error: 'Unknown action' });
            }
        } catch (e) {
            console.error('[VERITAS] Handler error:', e);
            sendResponse({ error: e.message });
        }

        // Every branch has already responded synchronously; returning `true` (keep the
        // channel open) is harmless here.
        return true;
    });

    console.log('[VERITAS] Content script ready on', window.location.hostname);

} // End of the load guard (`window.__VERITAS_LOADED__`).