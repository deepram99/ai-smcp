from __future__ import annotations

from .retrieval_core import build_indexes, keyword_search


def rebuild_keyword_index(mode: str = "smoke") -> dict:
    return build_indexes(mode)

