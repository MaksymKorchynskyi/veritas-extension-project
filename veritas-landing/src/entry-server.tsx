/**
 * Server-side rendering entry, used only at build time.
 *
 * `vite build --ssr src/entry-server.tsx` bundles this module into
 * `dist-server/`, and scripts/prerender.mjs calls {@link render} to inline the
 * markup into `dist/index.html`. The page therefore ships as static HTML (fast
 * first paint, crawlable) and src/main.tsx hydrates it in the browser.
 */
import { StrictMode } from 'react';
import { renderToString } from 'react-dom/server';
import App from './App';

/**
 * Renders the whole landing page to an HTML string.
 *
 * Keep the tree identical to the one in src/main.tsx: hydration expects the
 * client's first render to produce the same markup.
 *
 * @returns Markup that replaces the app placeholder in `dist/index.html`.
 */
export function render() {
  return renderToString(
    <StrictMode>
      <App />
    </StrictMode>,
  );
}
