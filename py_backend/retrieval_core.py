from __future__ import annotations

import hashlib
import math
import re
import time
from collections import defaultdict, deque
from typing import Any

from .paths import DIRS
from .storage import read_rows, write_json

ACCESS_ORDER = ["public", "internal", "pm_leadership", "steering_committee", "restricted"]


def allowed(scope: str, role: str) -> bool:
    try:
        return ACCESS_ORDER.index(scope or "internal") <= ACCESS_ORDER.index(role or "internal")
    except ValueError:
        return False


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def stable_vector(text: str, dim: int = 128) -> list[float]:
    vec = [0.0] * dim
    for tok in tokens(text):
        h = int(hashlib.sha256(tok.encode("utf-8")).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def load_table(name: str, mode: str = "smoke") -> list[dict[str, Any]]:
    synthetic = read_rows(DIRS["synthetic"] / mode / f"{name}.parquet") or read_rows(DIRS["structured"] / f"{name}.parquet")
    processed = read_rows(DIRS["processed"] / f"{name}.parquet")
    rows = synthetic + processed
    if name == "doc_chunks":
        return [row for row in rows if str(row.get("active_flag", "True")).lower() in {"true", "1", "yes"}]
    return rows


def build_indexes(mode: str = "smoke") -> dict[str, Any]:
    chunks = load_table("doc_chunks", mode)
    rows = load_table("row_narratives", mode)
    edges = load_table("graph_edges", mode)
    vector_rows = []
    for row in chunks:
        text = row.get("chunk_text", "")
        vector_rows.append({"id": row["chunk_id"], "kind": "chunk", "text": text, "vector": stable_vector(text), "metadata": row})
    for row in rows:
        text = row.get("narrative", "")
        vector_rows.append({"id": row["row_id"], "kind": "row", "text": text, "vector": stable_vector(text), "metadata": row})
    keyword = [{"id": v["id"], "kind": v["kind"], "terms": tokens(v["text"]), "text": v["text"], "metadata": v["metadata"]} for v in vector_rows]
    write_json(DIRS["faiss"] / f"{mode}_fallback_vectors.json", vector_rows)
    write_json(DIRS["keyword"] / f"{mode}_keyword.json", keyword)
    write_json(DIRS["graph"] / f"{mode}_graph.json", edges)
    manifest = {"mode": mode, "dense_backend": "deterministic_hash_vectors", "faiss_available": False, "embedding_count": len(vector_rows), "keyword_docs": len(keyword), "graph_edges": len(edges)}
    try:
        import faiss  # type: ignore  # noqa: F401
        manifest["faiss_available"] = True
        manifest["dense_backend"] = "faiss-ready fallback vectors (FAISS import available)"
    except Exception as exc:
        manifest["faiss_error"] = f"FAISS unavailable; install faiss-cpu to enable native FAISS. Detail: {exc}"
    write_json(DIRS["manifests"] / f"{mode}_index_manifest.json", manifest)
    return manifest


def keyword_search(question: str, mode: str = "smoke", role: str = "steering_committee", top_k: int = 20) -> list[dict[str, Any]]:
    q = set(tokens(question))
    docs = read_index("keyword", mode)
    scored = []
    for ix, row in enumerate(docs):
        meta = row.get("metadata", {})
        if not allowed(meta.get("access_scope", "internal"), role):
            continue
        overlap = len(q.intersection(set(row.get("terms", []))))
        if overlap:
            scored.append(result(row, overlap / max(1, len(q)), "keyword", ix))
    return sorted(scored, key=lambda r: r["score"], reverse=True)[:top_k]


def dense_search(question: str, mode: str = "smoke", role: str = "steering_committee", top_k: int = 20) -> list[dict[str, Any]]:
    qv = stable_vector(question)
    rows = read_index("faiss", mode)
    scored = []
    for ix, row in enumerate(rows):
        meta = row.get("metadata", {})
        if not allowed(meta.get("access_scope", "internal"), role):
            continue
        score = cosine(qv, row.get("vector", []))
        if score > 0:
            scored.append(result(row, score, "dense", ix))
    return sorted(scored, key=lambda r: r["score"], reverse=True)[:top_k]


def structured_search(question: str, mode: str = "smoke", role: str = "steering_committee", top_k: int = 20) -> list[dict[str, Any]]:
    q = set(tokens(question))
    out = []
    tables = ["projects", "milestones", "status_snapshots", "risks", "issues", "dependencies", "decisions", "actions", "financials", "evidence_register"]
    for table in tables:
        for ix, row in enumerate(load_table(table, mode)):
            if not allowed(row.get("access_scope", "internal"), role):
                continue
            text = " ".join(str(v) for v in row.values())
            overlap = len(q.intersection(tokens(text)))
            if "p200" in q and row.get("project_id") == "P200":
                overlap += 3
            if overlap:
                out.append({"id": row.get("evidence_id") or row.get(f"{table[:-1]}_id") or row.get("project_id") or f"{table}-{ix}", "kind": "structured", "text": text, "metadata": row, "score": float(overlap), "source": "structured", "source_table": table})
    return sorted(out, key=lambda r: r["score"], reverse=True)[:top_k]


def graph_search(seed_ids: list[str], mode: str = "smoke", role: str = "steering_committee", hops: int = 2, top_k: int = 20) -> list[dict[str, Any]]:
    edges = read_index("graph", mode)
    adj: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for edge in edges:
        adj[edge["source_node_id"]].append(edge)
        rev = dict(edge)
        rev["source_node_id"], rev["target_node_id"] = edge["target_node_id"], edge["source_node_id"]
        adj[rev["source_node_id"]].append(rev)
    seen = set(seed_ids)
    queue = deque([(seed, [], 0) for seed in seed_ids])
    out = []
    evidence = {e["evidence_id"]: e for e in load_table("evidence_register", mode)}
    while queue and len(out) < top_k:
        node, path, depth = queue.popleft()
        if depth >= hops:
            continue
        for edge in adj.get(node, []):
            next_node = edge["target_node_id"]
            next_path = path + [edge["source_node_id"], next_node] if not path else path + [next_node]
            ev = evidence.get(edge.get("evidence_id", ""))
            if ev and allowed(ev.get("access_scope", "internal"), role):
                out.append({"id": ev["evidence_id"], "kind": "graph", "text": ev["evidence_text"], "metadata": ev, "score": float(edge.get("confidence", 0.5)), "source": "graph", "graph_path": "->".join(dict.fromkeys(next_path))})
            if next_node not in seen:
                seen.add(next_node)
                queue.append((next_node, next_path, depth + 1))
    return out


def retrieve(question: str, mode: str = "smoke", role: str = "steering_committee") -> dict[str, Any]:
    start = time.perf_counter()
    if not (DIRS["keyword"] / f"{mode}_keyword.json").exists():
        build_indexes(mode)
    kw = keyword_search(question, mode, role)
    dense = dense_search(question, mode, role)
    struct = structured_search(question, mode, role)
    seed_ids = ["P200"] + [r["metadata"].get("source_id", "") for r in kw[:5] if r.get("metadata")]
    graph = graph_search([s for s in seed_ids if s], mode, role)
    fused = rrf_fuse({"keyword": kw, "dense": dense, "structured": struct, "graph": graph})
    reranked = rerank(question, fused)
    return {"keyword": kw, "dense": dense, "structured": struct, "graph": graph, "fused": fused, "reranked": reranked[:12], "diagnostics": {"elapsed_ms": round((time.perf_counter() - start) * 1000, 2), "counts": {"keyword": len(kw), "dense": len(dense), "structured": len(struct), "graph": len(graph), "fused": len(fused)}}}


def read_index(kind: str, mode: str) -> list[dict[str, Any]]:
    path = {"keyword": DIRS["keyword"] / f"{mode}_keyword.json", "faiss": DIRS["faiss"] / f"{mode}_fallback_vectors.json", "graph": DIRS["graph"] / f"{mode}_graph.json"}[kind]
    from .storage import read_json

    return read_json(path, [])


def result(row: dict[str, Any], score: float, source: str, ix: int) -> dict[str, Any]:
    return {"id": row["id"], "kind": row.get("kind", "chunk"), "text": row.get("text", ""), "metadata": row.get("metadata", {}), "score": float(score), "source": source, "rank": ix + 1}


def rrf_fuse(result_sets: dict[str, list[dict[str, Any]]], k: int = 60) -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    for source, rows in result_sets.items():
        for rank, row in enumerate(rows, start=1):
            rid = row.get("metadata", {}).get("evidence_id") or row["id"]
            item = by_id.setdefault(rid, {**row, "id": rid, "retrieval_sources": [], "rrf_score": 0.0, "ranks": {}})
            item["rrf_score"] += 1.0 / (k + rank)
            item["retrieval_sources"].append(source)
            item["ranks"][source] = rank
            if row.get("graph_path") and not item.get("graph_path"):
                item["graph_path"] = row["graph_path"]
            if len(row.get("text", "")) > len(item.get("text", "")):
                item["text"] = row["text"]
    return sorted(by_id.values(), key=lambda r: r["rrf_score"], reverse=True)


def rerank(question: str, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    q = set(tokens(question))
    for row in rows:
        meta = row.get("metadata", {})
        text_score = len(q.intersection(tokens(row.get("text", "")))) / max(1, len(q))
        strength = {"high": 0.25, "medium": 0.15, "low": 0.05}.get(str(meta.get("evidence_strength", "")).lower(), 0.1)
        graph_bonus = 0.12 if "graph" in row.get("retrieval_sources", []) or row.get("source") == "graph" else 0.0
        row["rerank_score"] = row.get("rrf_score", 0.0) + text_score + strength + graph_bonus
        row["reranker"] = "deterministic_fallback"
    return sorted(rows, key=lambda r: r["rerank_score"], reverse=True)
