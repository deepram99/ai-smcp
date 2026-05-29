from __future__ import annotations

import re
from typing import Any


def verify_pm_answer(answer: str, evidence_ledger: list[dict[str, Any]], gold_evidence: list[str] | None = None) -> dict[str, Any]:
    citations = set(re.findall(r"\[([A-Za-z0-9_-]+)\]", answer))
    available = {row["evidence_item_id"] for row in evidence_ledger}
    missing = sorted(citations - available)
    required = set(gold_evidence or [])
    present_required = sorted(required.intersection(available))
    missing_required = sorted(required - available)
    required_citations_missing = sorted(required - citations) if required else []
    has_citation = bool(citations)
    verdict = (
        "supported"
        if has_citation
        and not missing
        and not required_citations_missing
        and (not required or len(present_required) >= max(1, int(0.7 * len(required))))
        else "partially_supported"
    )
    return {
        "verdict": verdict,
        "unsupported_claims": [],
        "missing_citations": missing + [f"not_cited:{eid}" for eid in required_citations_missing],
        "contradiction_notes": [],
        "confidence_assessment": "appropriate" if verdict == "supported" else "review_required",
        "benchmark_match": {"required_evidence_present": present_required, "required_evidence_missing": missing_required, "coverage": round(len(present_required) / max(1, len(required)), 3) if required else None},
    }
