from __future__ import annotations

from pathlib import Path
from typing import Any

from .answer_ollama import ollama_available
from .paths import DIRS
from .storage import read_json, read_rows


def get_diagnostics(mode: str = "smoke") -> dict[str, Any]:
    return {
        "ollama_available": ollama_available(),
        "model_note": "If unavailable, run ollama serve and pull configured models.",
        "index_manifest": read_json(DIRS["manifests"] / f"{mode}_index_manifest.json", {}),
        "data_counts": {
            "projects": len(read_rows(DIRS["synthetic"] / mode / "projects.parquet")),
            "synthetic_doc_chunks": len(read_rows(DIRS["synthetic"] / mode / "doc_chunks.parquet")),
            "processed_doc_chunks": len(read_rows(DIRS["processed"] / "doc_chunks.parquet")),
            "synthetic_row_narratives": len(read_rows(DIRS["synthetic"] / mode / "row_narratives.parquet")),
            "processed_row_narratives": len(read_rows(DIRS["processed"] / "row_narratives.parquet")),
            "processed_documents": len(read_rows(DIRS["processed"] / "documents.parquet")),
            "graph_edges": len(read_rows(DIRS["synthetic"] / mode / "graph_edges.parquet")),
            "test_questions": len(read_rows(DIRS["questions"] / f"{mode}_questions.csv")),
        },
        "index_sizes_bytes": {p.name: p.stat().st_size for p in list(Path(DIRS["faiss"]).glob("*")) + list(Path(DIRS["keyword"]).glob("*")) + list(Path(DIRS["graph"]).glob("*")) if p.is_file()},
        "last_ingestion": read_json(DIRS["logs"] / "ingestion" / "last_ingestion_report.json", {"status": "not_run"}),
        "last_benchmark": read_json(DIRS["logs"] / "benchmark" / f"{mode}_benchmark_results.json", {}),
    }
