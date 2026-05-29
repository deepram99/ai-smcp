from __future__ import annotations

from pathlib import Path

ROOT = Path("C:/ai-smcp")

DIRS = {
    "synthetic": ROOT / "data" / "synthetic",
    "processed": ROOT / "data" / "processed",
    "structured": ROOT / "data" / "structured",
    "tests": ROOT / "tests",
    "gold": ROOT / "tests" / "gold",
    "questions": ROOT / "tests" / "test_questions",
    "faiss": ROOT / "indexes" / "faiss",
    "keyword": ROOT / "indexes" / "keyword",
    "graph": ROOT / "indexes" / "graph",
    "manifests": ROOT / "indexes" / "manifests",
    "logs": ROOT / "logs",
    "cache": ROOT / "cache",
}


def ensure_dirs() -> None:
    """Create required project directories."""
    for path in DIRS.values():
        path.mkdir(parents=True, exist_ok=True)


def mode_dir(mode: str) -> Path:
    path = DIRS["synthetic"] / mode
    path.mkdir(parents=True, exist_ok=True)
    return path

