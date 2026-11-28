import hashlib
import re
import unicodedata

_WORD_RE = re.compile(r"[a-z0-9]+")
_FALLBACK_PREFIX = "video-"


def slugify(title: str, max_length: int = 60) -> str:
    """Return a URL/file-safe slug for a video title.

    Titles with no surviving ASCII words return a stable "video-<8 hex>"
    fallback hashed from the original title; the fallback is returned
    untruncated regardless of max_length.
    """
    if max_length <= 0:
        raise ValueError(f"max_length must be positive, got {max_length}")
    ascii_text = (
        unicodedata.normalize("NFKD", title)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )
    slug = _truncate("-".join(_WORD_RE.findall(ascii_text)), max_length)
    return slug or _fallback(title)


def _truncate(slug: str, max_length: int) -> str:
    if len(slug) <= max_length:
        return slug
    head, sep, _ = slug[: max_length + 1].rpartition("-")
    return head if sep else slug[:max_length]


def _fallback(title: str) -> str:
    return _FALLBACK_PREFIX + hashlib.sha256(title.encode("utf-8")).hexdigest()[:8]
