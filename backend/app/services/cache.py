"""In-memory cache of analysis results.

An analysis costs several LLM calls and web searches, so repeated requests for the same
article are answered from a bounded LRU cache with a time-to-live. The cache lives in the
memory of a single worker process: it is not shared between workers and is lost on
restart.
"""

import hashlib
import time
from collections import OrderedDict

from app.models.schemas import AnalysisResponse

DEFAULT_TTL_S = 3600 * 12  # 12 hours
DEFAULT_MAX_ENTRIES = 512


class AnalysisCache:
    """Size-bounded LRU cache of `AnalysisResponse` objects with per-entry expiry.

    An entry expires `ttl_s` seconds after it was stored; reading it refreshes its LRU
    position but not its expiry time. The cache is not thread-safe and is meant to be
    used from the event loop of one worker process.
    """

    def __init__(
        self, ttl_s: float = DEFAULT_TTL_S, max_entries: int = DEFAULT_MAX_ENTRIES
    ) -> None:
        """Create an empty cache.

        Args:
            ttl_s: Time-to-live of an entry, in seconds.
            max_entries: Maximum number of entries; the least recently used entries are
                evicted first.
        """
        self._ttl_s = ttl_s
        self._max_entries = max_entries
        self._items: OrderedDict[str, tuple[float, AnalysisResponse]] = OrderedDict()

    @staticmethod
    def make_key(domain: str, headline: str, language: str, text: str) -> str:
        """Build a cache key from the article's domain, headline, language and full text.

        The fields are joined with the ASCII unit separator (U+001F), which does not occur
        in normal text, so field boundaries stay unambiguous; the result is hashed with
        SHA-256 to keep keys short.
        """
        raw = "\x1f".join((domain, headline, language, text))
        return hashlib.sha256(raw.encode()).hexdigest()

    def get(self, key: str) -> AnalysisResponse | None:
        """Return the cached response for `key`, or None if it is missing or expired.

        Expired entries are evicted lazily on access. A hit marks the entry as the most
        recently used one.
        """
        item = self._items.get(key)
        if item is None:
            return None
        stored_at, response = item
        if time.monotonic() - stored_at >= self._ttl_s:
            del self._items[key]
            return None
        self._items.move_to_end(key)
        return response

    def set(self, key: str, response: AnalysisResponse) -> None:
        """Store `response` under `key`, evicting least recently used entries over the limit."""
        self._items[key] = (time.monotonic(), response)
        self._items.move_to_end(key)
        while len(self._items) > self._max_entries:
            self._items.popitem(last=False)

    def __len__(self) -> int:
        """Return the number of entries, including expired ones not yet evicted."""
        return len(self._items)
