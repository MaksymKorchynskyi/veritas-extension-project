/**
 * Small React hooks and helpers shared by the landing page components.
 */
import { useEffect, useRef, useState } from 'react';

/** Options of {@link useInView}. */
interface InViewOptions {
  /** Stop observing after the first intersection. */
  once?: boolean;
  /**
   * IntersectionObserver root margin. The default shrinks the viewport by 12%
   * at the bottom, so elements reveal once they are slightly inside it.
   */
  rootMargin?: string;
  /** Visible fraction of the element that counts as "in view" (0 = any pixel). */
  threshold?: number;
}

/**
 * Tracks whether an element is in the viewport (IntersectionObserver).
 *
 * The flag starts as `false`, both on the server and on the first client
 * render, so prerendered content and hydration agree; it flips after mount.
 *
 * @returns A ref to attach to the observed element and the current flag.
 */
export function useInView<T extends Element>({ once = true, rootMargin = '0px 0px -12% 0px', threshold = 0 }: InViewOptions = {}) {
  const ref = useRef<T>(null);
  const [inView, setInView] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(
      ([entry]) => {
        // Also count elements the reader has already scrolled past (anchor
        // jumps, reloads mid-page) so nothing above the viewport stays hidden.
        const passed = once && entry.boundingClientRect.top < 0;
        if (entry.isIntersecting || passed) {
          setInView(true);
          if (once) io.disconnect();
        } else if (!once) {
          setInView(false);
        }
      },
      { rootMargin, threshold },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [once, rootMargin, threshold]);

  return [ref, inView] as const;
}

/**
 * Copies text to the clipboard and exposes a short-lived "copied" flag.
 *
 * @param timeout - How long, in ms, `copied` stays `true` after a successful copy.
 * @returns The `copied` flag and an async `copy(text)` function that never throws.
 */
export function useCopy(timeout = 1800) {
  const [copied, setCopied] = useState(false);
  const timer = useRef<number | undefined>(undefined);

  // Clear a pending reset on unmount so it never updates an unmounted component.
  useEffect(() => () => window.clearTimeout(timer.current), []);

  const copy = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      window.clearTimeout(timer.current);
      timer.current = window.setTimeout(() => setCopied(false), timeout);
    } catch {
      // Clipboard can be unavailable (insecure context, denied permission).
      setCopied(false);
    }
  };

  return { copied, copy };
}

/**
 * Joins the truthy class names with spaces (a minimal `clsx`), so conditional
 * classes can be written as `cx('a', isActive && 'b')`.
 */
export const cx = (...parts: Array<string | false | null | undefined>) => parts.filter(Boolean).join(' ');
