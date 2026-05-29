from __future__ import annotations

from .retrieval_core import rerank


def rerank_evidence(question: str, candidates: list[dict]) -> list[dict]:
    return rerank(question, candidates)

