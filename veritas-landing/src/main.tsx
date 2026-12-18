/**
 * Client entry point of the landing page.
 *
 * Loads the self-hosted fonts (Fontsource, so the page makes no third-party
 * requests) and the global stylesheet, then mounts {@link App} into `#root`.
 */
import { StrictMode } from 'react';
import { createRoot, hydrateRoot } from 'react-dom/client';
import '@fontsource/instrument-serif/latin-400.css';
import '@fontsource/instrument-serif/latin-400-italic.css';
import '@fontsource-variable/manrope/wght.css';
import './styles/global.css';
import App from './App';

// `#root` is defined in index.html, so the non-null assertion is safe.
const container = document.getElementById('root')!;
// Must match the tree rendered by src/entry-server.tsx, or hydration fails.
const app = (
  <StrictMode>
    <App />
  </StrictMode>
);

// The production build is prerendered (scripts/prerender.mjs), so hydrate it;
// the dev server serves an empty root, so render from scratch there.
if (container.firstElementChild) {
  hydrateRoot(container, app);
} else {
  createRoot(container).render(app);
}
