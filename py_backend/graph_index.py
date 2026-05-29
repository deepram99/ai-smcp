from __future__ import annotations

from .retrieval_core import build_indexes


def rebuild_graph_index(mode: str = "smoke") -> dict:
    return build_indexes(mode)

