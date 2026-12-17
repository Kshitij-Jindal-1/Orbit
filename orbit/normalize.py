"""Turn Hindi, Hinglish, and English into one comparable string."""

from __future__ import annotations

import re

_SPACE = re.compile(r"\s+")
_PUNCT = re.compile(r"[^\w\s]+", re.UNICODE)


def normalize(text: str) -> str:
    lowered = text.strip().lower().replace("’", "'")
    cleaned = _PUNCT.sub(" ", lowered)
    return _SPACE.sub(" ", cleaned).strip()
