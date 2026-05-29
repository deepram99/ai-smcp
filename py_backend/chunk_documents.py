from __future__ import annotations

from .synthetic_generator import generate_synthetic_pm_universe


def process_changed_files(mode: str = "smoke") -> dict:
    """For v1 smoke, canonical chunks are generated with the synthetic universe."""
    report = generate_synthetic_pm_universe(mode)
    report["incremental_note"] = "Synthetic smoke chunks refreshed; manifest ingestion uses hash-based skip state."
    return report

