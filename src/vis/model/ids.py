from __future__ import annotations

import hashlib


def stable_id(kind: str, *parts: str) -> str:
    normalized = "::".join([kind, *parts])
    digest = hashlib.sha1(normalized.encode("utf-8")).hexdigest()[:12]
    return f"{kind}:{digest}"
