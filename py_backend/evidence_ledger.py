from __future__ import annotations

from typing import Any


def build_evidence_ledger(reranked: list[dict[str, Any]], limit: int = 8) -> list[dict[str, Any]]:
    """Build an auditable evidence ledger from reranked retrieval output."""
    ledger = []
    for ix, row in enumerate(reranked[:limit], start=1):
        meta = row.get("metadata", {})
        evidence_id = meta.get("evidence_id") or row.get("id")
        ranks = row.get("ranks", {})
        ledger.append({
            "evidence_item_id": evidence_id,
            "source_type": meta.get("source_type") or row.get("kind"),
            "source_table": row.get("source_table", ""),
            "source_id": meta.get("source_id") or row.get("id"),
            "doc_id": meta.get("doc_id", ""),
            "chunk_id": meta.get("chunk_id", row.get("id") if row.get("kind") == "chunk" else ""),
            "project_id": meta.get("project_id", ""),
            "program_id": meta.get("program_id", ""),
            "artifact_type": meta.get("artifact_type", meta.get("source_type", "")),
            "claim_supported": True,
            "evidence_text": row.get("text") or meta.get("evidence_text", ""),
            "evidence_strength": meta.get("evidence_strength", ""),
            "recency": meta.get("reporting_week", meta.get("date_effective", "")),
            "retrieval_sources": ",".join(row.get("retrieval_sources", [row.get("source", "")])),
            "keyword_rank": ranks.get("keyword", ""),
            "dense_rank": ranks.get("dense", ""),
            "structured_rank": ranks.get("structured", ""),
            "graph_rank": ranks.get("graph", ""),
            "rrf_score": row.get("rrf_score", 0.0),
            "rerank_score": row.get("rerank_score", row.get("score", 0.0)),
            "graph_distance": row.get("graph_distance", ""),
            "graph_path": row.get("graph_path", ""),
            "used_in_answer": ix <= limit,
            "citation_label": f"[{evidence_id}]",
        })
    return ledger

