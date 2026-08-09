"""Instagram URL normalization, used as the dedup key for Posts."""

from __future__ import annotations

from urllib.parse import urlsplit


def normalize_instagram_url(raw_url: str) -> str:
    """Canonicalize an Instagram post/reel URL for dedup comparison.

    - forces https://www.instagram.com host
    - strips query string and fragment (tracking params, igsh, etc.)
    - ensures a single trailing slash
    - leaves the path (/p/<code>/, /reel/<code>/) untouched otherwise
    """
    raw_url = raw_url.strip()
    parts = urlsplit(raw_url)
    path = parts.path
    if not path.endswith("/"):
        path += "/"
    # collapse any accidental double slashes in the path
    while "//" in path:
        path = path.replace("//", "/")
    return f"https://www.instagram.com{path}"
