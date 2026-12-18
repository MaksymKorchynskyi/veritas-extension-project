"""Shared helper functions."""

import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


def get_domain(url: str) -> str:
    """Extract the bare domain name from a URL.

    Args:
        url: Absolute URL of the article.

    Returns:
        The lower-cased host without port, credentials or a leading `www.`; an empty
        string if the URL has no host or cannot be parsed.
    """
    try:
        domain = urlparse(url).hostname or ""
    except ValueError as exc:
        logger.error("Error parsing domain from %s: %s", url, exc)
        return ""
    return domain.removeprefix("www.")
