from __future__ import annotations

from .retrieval_core import graph_search


def run_lazy_graph_expansion(seed_nodes: list[str], mode: str = "smoke", access_role: str = "steering_committee") -> list[dict]:
    return graph_search(seed_nodes, mode, access_role, hops=2)

