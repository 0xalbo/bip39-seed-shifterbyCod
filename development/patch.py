"""Small, fail-closed adapters for the pinned 2.5.0 PC review fixture."""

from base64 import b64encode
from hashlib import sha256


def replace_once(source: str, old: str, new: str) -> str:
    if not old or source.count(old) != 1:
        raise ValueError(f"Expected one match for {old[:50]!r}")
    return source.replace(old, new, 1)


def _token(html: str, tag: str) -> str:
    opening, closing = f"<{tag}>", f"</{tag}>"
    if html.count(opening) != 1 or html.count(closing) != 1:
        raise ValueError(f"Unexpected {tag} structure")
    body, end, _ = html.partition(opening)[2].partition(closing)
    if not end or not body:
        raise ValueError(f"Missing inline {tag}")
    digest = b64encode(sha256(body.encode("utf-8")).digest()).decode("ascii")
    return f"{tag}-src 'sha256-{digest}'"


def refresh_policy(original: str, candidate: str) -> str:
    """Replace only the original inline hash tokens. Never relax a directive."""
    for tag in ("style", "script"):
        if f"<{tag}>" in original or f"<{tag}>" in candidate:
            candidate = replace_once(candidate, _token(original, tag), _token(candidate, tag))
    return candidate
