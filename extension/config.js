/**
 * @file Shared runtime configuration for the VERITAS extension.
 *
 * Loaded as a classic script before the code that needs it: through `importScripts()`
 * in the service worker (background.js) and through `<script>` tags in popup.html and
 * parsed_text.html. That is why it declares a plain global instead of exporting an
 * ES module binding.
 */

/**
 * Base URL of the VERITAS FastAPI backend, without a trailing slash.
 *
 * The extension calls `POST /analyze` and `GET /health` on it. The origin must also be
 * listed in `host_permissions` in manifest.json, otherwise the requests are blocked.
 *
 * @type {string}
 */
const VERITAS_API_BASE_URL = 'http://127.0.0.1:8000';
