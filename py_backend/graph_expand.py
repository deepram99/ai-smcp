from __future__ import annotations

from .retrieval_core import graph_search


def expand_pm_graph(seed_nodes: list[str], mode: str = "smoke", access_role: str = "steering_committee", hops: int = 2) -> list[dict]:
    return graph_search(seed_nodes, mode, access_role, hops)

