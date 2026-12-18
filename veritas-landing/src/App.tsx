/**
 * Page composition: the header, the content sections of `<main>` and the footer.
 * Shared by the client entry (src/main.tsx) and the prerender entry
 * (src/entry-server.tsx).
 */
import { Features } from './components/Features';
import { Footer } from './components/Footer';
import { Header } from './components/Header';
import { Hero } from './components/Hero';
import { Highlights } from './components/Highlights';
import { HowItWorks } from './components/HowItWorks';
import { Scoring } from './components/Scoring';
import { Stack } from './components/Stack';
import { Steps } from './components/Steps';

/**
 * Root component: the whole single-page layout in reading order.
 *
 * The skip link is the first focusable element and jumps keyboard users past
 * the header; `tabIndex={-1}` on `<main>` lets it receive that focus. Section
 * ids (`#features`, `#how-it-works`, `#scoring`, `#quick-start`) are the anchor
 * targets listed in `NAV` (src/lib/links.ts).
 */
export default function App() {
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <Header />
      <main id="main" tabIndex={-1}>
        <Hero />
        <Stack />
        <Features />
        <Steps />
        <HowItWorks />
        <Highlights />
        <Scoring />
      </main>
      <Footer />
    </>
  );
}
