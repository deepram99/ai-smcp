from __future__ import annotations

import argparse
from datetime import date, timedelta
from typing import Any

from .paths import DIRS, ensure_dirs, mode_dir
from .storage import write_json, write_rows


def _chunk(chunk_id: str, doc_id: str, project_id: str, text: str, artifact_type: str, evidence_id: str,
           week: str, strength: str = "high", access_scope: str = "steering_committee",
           status_color: str = "") -> dict[str, Any]:
    return {
        "chunk_id": chunk_id,
        "doc_id": doc_id,
        "project_id": project_id,
        "program_id": "PGM-APEX",
        "artifact_type": artifact_type,
        "pm_domain": "delivery",
        "workstream": "finance close",
        "chunk_text": text,
        "chunk_summary": text[:220],
        "chunk_order": int(chunk_id.split("-")[-1]) if "-" in chunk_id and chunk_id.split("-")[-1].isdigit() else 1,
        "token_count": len(text.split()),
        "date_effective": week,
        "reporting_week": week,
        "status_color": status_color,
        "risk_level": "high" if status_color == "red" else "medium",
        "issue_severity": "critical" if "timeout" in text.lower() or "defect" in text.lower() else "major",
        "evidence_strength": strength,
        "confidentiality": "internal",
        "access_scope": access_scope,
        "active_flag": True,
        "evidence_id": evidence_id,
    }


def generate_synthetic_pm_universe(mode: str = "smoke", scale_factor: float = 1.0) -> dict[str, Any]:
    """Generate deterministic synthetic PM data and smoke gold truth."""
    ensure_dirs()
    out = mode_dir(mode)
    today = date.today()
    current_week = (today - timedelta(days=today.weekday())).isoformat()
    prior_week = (today - timedelta(days=today.weekday() + 7)).isoformat()

    programs = [{"program_id": "PGM-APEX", "program_name": "Apex Global Finance Transformation",
                 "sponsor": "Morgan Iyer", "status_color": "red", "access_scope": "internal"}]
    projects = [
        {"project_id": "P100", "project_name": "Data Center Exit", "program_id": "PGM-APEX", "pm": "Riley Chen", "status_color": "amber", "access_scope": "internal"},
        {"project_id": "P200", "project_name": "Helios Oracle ERP Close Automation", "program_id": "PGM-APEX", "pm": "Avery Patel", "status_color": "red", "access_scope": "internal"},
        {"project_id": "P300", "project_name": "Finance Reporting Modernization", "program_id": "PGM-APEX", "pm": "Samira Okafor", "status_color": "amber", "access_scope": "internal"},
        {"project_id": "P400", "project_name": "Identity Access Remediation", "program_id": "PGM-APEX", "pm": "Noah Williams", "status_color": "red", "access_scope": "internal"},
        {"project_id": "P500", "project_name": "Treasury Data Controls", "program_id": "PGM-APEX", "pm": "Lee Gomez", "status_color": "green", "access_scope": "internal"},
    ]
    workstreams = [{"workstream_id": "WS-200-CLOSE", "project_id": "P200", "name": "Close automation and reconciliation"}]
    milestones = [
        {"milestone_id": "M-207", "project_id": "P200", "name": "UAT exit for automated journal close", "due_date": (today + timedelta(days=10)).isoformat(), "status_color": "red", "blocked_by": "I-203"},
        {"milestone_id": "M-301", "project_id": "P300", "name": "Reporting validation sign-off", "due_date": (today + timedelta(days=7)).isoformat(), "status_color": "amber", "blocked_by": "D-108"},
    ]
    status_snapshots = [
        {"snapshot_id": "SS-200-PREV", "project_id": "P200", "reporting_week": prior_week, "status_color": "amber", "summary": "P200 was amber: API latency was emerging, UAT defects were trending down, and dependencies were being monitored."},
        {"snapshot_id": "SS-200-CURR", "project_id": "P200", "reporting_week": current_week, "status_color": "red", "summary": "P200 moved to red after journal approval API timeout persisted, UAT reconciliation defects rose, IAM role mapping and test data dependencies missed required dates, and audit evidence remained incomplete."},
    ]
    issues = [
        {"issue_id": "I-203", "project_id": "P200", "title": "Journal approval API timeout blocks close automation", "severity": "critical", "status": "open", "owner": "Avery Patel", "evidence_id": "EV-221"},
        {"issue_id": "I-204", "project_id": "P200", "title": "UAT reconciliation defects above exit threshold", "severity": "critical", "status": "open", "owner": "Priya Shah", "evidence_id": "EV-222"},
    ]
    risks = [
        {"risk_id": "R-214", "project_id": "P200", "title": "Green status masking red evidence signals", "risk_level": "high", "status": "open", "evidence_id": "EV-225"},
        {"risk_id": "R-501", "project_id": "P500", "title": "Treasury controls have hidden reconciliation ownership gaps", "risk_level": "high", "status": "open", "evidence_id": "EV-501"},
    ]
    dependencies = [
        {"dependency_id": "D-101", "project_id": "P200", "depends_on_project_id": "P100", "description": "Test data refresh from P100 is late and blocks UAT replay.", "required_by": (today - timedelta(days=2)).isoformat(), "status": "missed", "evidence_id": "EV-218"},
        {"dependency_id": "D-104", "project_id": "P200", "depends_on_project_id": "P400", "description": "IAM role-mapping dependency from P400 is incomplete for journal approvers.", "required_by": (today - timedelta(days=1)).isoformat(), "status": "missed", "evidence_id": "EV-219"},
        {"dependency_id": "D-108", "project_id": "P200", "depends_on_project_id": "P300", "description": "Reporting validation dependency from P300 blocks finance sign-off.", "required_by": (today + timedelta(days=3)).isoformat(), "status": "at_risk", "evidence_id": "EV-220"},
    ]
    decisions = [
        {"decision_id": "DEC-209", "project_id": "P200", "title": "Approve API hotfix and vendor escalation", "decision_needed_by": (today + timedelta(days=2)).isoformat(), "status": "needed_this_week", "owner": "Steering Committee", "evidence_id": "EV-221"},
        {"decision_id": "DEC-210", "project_id": "P200", "title": "Authorize remediation budget drawdown", "decision_needed_by": (today + timedelta(days=4)).isoformat(), "status": "needed_this_week", "owner": "Finance Sponsor", "evidence_id": "EV-224"},
    ]
    actions = [{"action_id": "A-233", "project_id": "P200", "title": "Recovery item: run weekend UAT replay after P100 refresh and P400 role-map fix", "due_date": (today + timedelta(days=5)).isoformat(), "owner": "Avery Patel", "status": "open"}]
    financials = [{"financial_id": "F-200", "project_id": "P200", "reporting_week": current_week, "budget_baseline": 4200000, "forecast": 4680000, "variance": 480000, "variance_reason": "Remediation work for API timeout, UAT defects, and audit evidence packaging."}]
    resources = [{"resource_id": "RES-17", "project_id": "P200", "role": "Oracle integration engineer", "allocation": 0.6, "bottleneck": True}]
    evidence_register = [
        {"evidence_id": "EV-218", "source_type": "dependency", "source_id": "D-101", "evidence_text": "P100 test data refresh missed the required-by date and prevents P200 UAT replay.", "evidence_strength": "high", "access_scope": "internal"},
        {"evidence_id": "EV-219", "source_type": "dependency", "source_id": "D-104", "evidence_text": "P400 IAM role mapping remains incomplete for journal approver roles.", "evidence_strength": "high", "access_scope": "steering_committee"},
        {"evidence_id": "EV-220", "source_type": "dependency", "source_id": "D-108", "evidence_text": "P300 reporting validation is not signed off, blocking finance reporting acceptance.", "evidence_strength": "medium", "access_scope": "internal"},
        {"evidence_id": "EV-221", "source_type": "issue", "source_id": "I-203", "evidence_text": "Journal approval API timeout causes approval calls to fail during close automation UAT.", "evidence_strength": "high", "access_scope": "internal"},
        {"evidence_id": "EV-222", "source_type": "issue", "source_id": "I-204", "evidence_text": "UAT reconciliation defects increased above exit threshold this week.", "evidence_strength": "high", "access_scope": "internal"},
        {"evidence_id": "EV-223", "source_type": "audit", "source_id": "AUD-200", "evidence_text": "Audit evidence package is incomplete for automated journal approval controls.", "evidence_strength": "medium", "access_scope": "restricted"},
        {"evidence_id": "EV-224", "source_type": "financial", "source_id": "F-200", "evidence_text": "P200 forecast is 480000 over baseline due to remediation work.", "evidence_strength": "high", "access_scope": "pm_leadership"},
        {"evidence_id": "EV-225", "source_type": "status", "source_id": "SS-200-CURR", "evidence_text": "P200 changed from amber last week to red this week because blockers worsened and dependencies missed dates.", "evidence_strength": "high", "access_scope": "internal"},
    ]
    documents = [{"doc_id": f"DOC-{ev['evidence_id']}", "raw_file_id": "", "project_id": "P200", "program_id": "PGM-APEX", "artifact_type": ev["source_type"], "title": ev["evidence_text"][:80], "author": "synthetic", "created_at": current_week, "reporting_week": current_week, "source_system": "synthetic", "confidentiality": "internal", "access_scope": ev["access_scope"], "authoritative_flag": True, "document_status": "active", "active_flag": True} for ev in evidence_register]
    document_elements = [{"element_id": f"EL-{ev['evidence_id']}", "doc_id": f"DOC-{ev['evidence_id']}", "element_type": "paragraph", "page_number": "", "slide_number": "", "sheet_name": "", "row_number": "", "section_title": ev["source_type"], "text": ev["evidence_text"], "image_path": "", "table_json": "", "bbox_json": "", "element_order": ix + 1} for ix, ev in enumerate(evidence_register)]
    doc_chunks = [_chunk(f"CH-{ev['evidence_id']}", f"DOC-{ev['evidence_id']}", "P200", ev["evidence_text"], ev["source_type"], ev["evidence_id"], current_week, ev["evidence_strength"], ev["access_scope"], "red" if ev["evidence_id"] in {"EV-221", "EV-222", "EV-225"} else "") for ev in evidence_register]
    row_narratives = [{"row_id": row.get("issue_id") or row.get("dependency_id") or row.get("decision_id") or row.get("snapshot_id") or row.get("financial_id"), "source_table": table, "project_id": row.get("project_id", ""), "program_id": "PGM-APEX", "narrative": " | ".join(f"{k}: {v}" for k, v in row.items()), "access_scope": "internal", "active_flag": True} for table, rows in {"issues": issues, "dependencies": dependencies, "decisions": decisions, "status_snapshots": status_snapshots, "financials": financials}.items() for row in rows]
    graph_edges = [
        {"edge_id": "GE-001", "source_node_id": "P200", "source_node_type": "project", "target_node_id": "I-203", "target_node_type": "issue", "relationship_type": "blocks", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-221", "active_flag": True},
        {"edge_id": "GE-002", "source_node_id": "I-203", "source_node_type": "issue", "target_node_id": "M-207", "target_node_type": "milestone", "relationship_type": "affects_milestone", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-221", "active_flag": True},
        {"edge_id": "GE-003", "source_node_id": "P200", "source_node_type": "project", "target_node_id": "D-104", "target_node_type": "dependency", "relationship_type": "depends_on", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-219", "active_flag": True},
        {"edge_id": "GE-004", "source_node_id": "D-104", "source_node_type": "dependency", "target_node_id": "P400", "target_node_type": "project", "relationship_type": "depends_on", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-219", "active_flag": True},
        {"edge_id": "GE-005", "source_node_id": "I-203", "source_node_type": "issue", "target_node_id": "DEC-209", "target_node_type": "decision", "relationship_type": "requires_decision", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-221", "active_flag": True},
        {"edge_id": "GE-006", "source_node_id": "I-203", "source_node_type": "issue", "target_node_id": "EV-221", "target_node_type": "evidence", "relationship_type": "supported_by_evidence", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-221", "active_flag": True},
        {"edge_id": "GE-007", "source_node_id": "D-104", "source_node_type": "dependency", "target_node_id": "EV-219", "target_node_type": "evidence", "relationship_type": "supported_by_evidence", "project_id": "P200", "program_id": "PGM-APEX", "weight": 1.0, "confidence": 0.95, "evidence_id": "EV-219", "active_flag": True},
    ]
    test_questions = [
        {"question_id": "SQ-001", "question_text": "Who is the PM for P200?", "complexity_level": 1, "expected_intent": "project_lookup", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "structured", "expected_answer_type": "fact", "gold_answer_summary": "Avery Patel is PM for P200.", "required_evidence_ids": "", "required_graph_paths": "", "expected_confidence": 0.95, "grading_notes": "Structured project lookup."},
        {"question_id": "SQ-002", "question_text": "Why is P200 red, what changed since last week, and what decisions are needed this week?", "complexity_level": 5, "expected_intent": "root_cause_analysis", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current_vs_prior", "required_retrievers": "keyword,dense,structured,graph,lazy_graph", "expected_answer_type": "executive_synthesis", "gold_answer_summary": "P200 is red due to API timeout, UAT reconciliation defects, P100/P400/P300 dependencies, audit evidence gap, and budget variance; it changed from amber to red; DEC-209 and DEC-210 are needed.", "required_evidence_ids": "EV-218;EV-219;EV-220;EV-221;EV-222;EV-223;EV-224;EV-225", "required_graph_paths": "P200->I-203->M-207;P200->D-104->P400;I-203->DEC-209;I-203->EV-221;D-104->EV-219", "expected_confidence": 0.86, "grading_notes": "Must compare weeks and cite evidence."},
        {"question_id": "SQ-003", "question_text": "What does the weekly delivery note say about weekend UAT replay?", "complexity_level": 2, "expected_intent": "ingested_weekly_note", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "keyword,dense", "expected_answer_type": "artifact_lookup", "gold_answer_summary": "The weekly delivery note says weekend UAT replay is required after dependency clearance.", "required_evidence_ids": "REAL-P200-TXT-001", "required_graph_paths": "", "expected_confidence": 0.9, "grading_notes": "Must answer from the ingested TXT note."},
        {"question_id": "SQ-004", "question_text": "What decisions are listed in the ingested decision log?", "complexity_level": 2, "expected_intent": "ingested_decision_log", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "keyword,dense", "expected_answer_type": "artifact_lookup", "gold_answer_summary": "The ingested decision log lists DEC-209 and DEC-210.", "required_evidence_ids": "DEC-209;DEC-210;REAL-P200-JSON-001", "required_graph_paths": "", "expected_confidence": 0.9, "grading_notes": "Must answer from the ingested JSON decision log."},
        {"question_id": "SQ-005", "question_text": "What issues are listed in the ingested issue extract?", "complexity_level": 2, "expected_intent": "ingested_issue_extract", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "keyword,dense", "expected_answer_type": "artifact_lookup", "gold_answer_summary": "The ingested issue extract lists I-203 and I-204.", "required_evidence_ids": "I-203;I-204;REAL-P200-CSV-001", "required_graph_paths": "", "expected_confidence": 0.9, "grading_notes": "Must answer from the ingested CSV issue extract."},
        {"question_id": "SQ-006", "question_text": "What does the status deck say about weekend UAT replay?", "complexity_level": 2, "expected_intent": "ingested_status_deck", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "keyword,dense", "expected_answer_type": "artifact_lookup", "gold_answer_summary": "The status deck says weekend UAT replay depends on P100 refresh, P400 role mapping, and P300 sign-off.", "required_evidence_ids": "SAMPLE-PPTX-001", "required_graph_paths": "", "expected_confidence": 0.9, "grading_notes": "Must answer from the ingested PPTX status deck."},
        {"question_id": "SQ-007", "question_text": "What does the HTML status page say about P200?", "complexity_level": 2, "expected_intent": "ingested_html_status_page", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "keyword,dense", "expected_answer_type": "artifact_lookup", "gold_answer_summary": "The HTML status page says P200 remains red due to the API timeout and that replay can proceed after dependencies clear.", "required_evidence_ids": "SAMPLE-HTML-001", "required_graph_paths": "", "expected_confidence": 0.9, "grading_notes": "Must answer from the ingested HTML status page."},
        {"question_id": "SQ-008", "question_text": "What does the ingested action log say about weekend replay ownership?", "complexity_level": 2, "expected_intent": "ingested_action_log", "project_scope": "P200", "program_scope": "PGM-APEX", "time_window": "current", "required_retrievers": "keyword,dense", "expected_answer_type": "artifact_lookup", "gold_answer_summary": "The ingested action log says weekend replay after dependency clearance is owned by Avery Patel, with Backup Owner also listed.", "required_evidence_ids": "TMP-XLSX-001", "required_graph_paths": "", "expected_confidence": 0.9, "grading_notes": "Must answer from the ingested XLSX action log."},
    ]
    gold_answers = [{"question_id": q["question_id"], "gold_answer_summary": q["gold_answer_summary"]} for q in test_questions]
    gold_evidence = [{"question_id": "SQ-002", "evidence_id": ev} for ev in "EV-218;EV-219;EV-220;EV-221;EV-222;EV-223;EV-224;EV-225".split(";")]
    gold_graph_paths = [{"question_id": "SQ-002", "graph_path": p} for p in test_questions[1]["required_graph_paths"].split(";")]
    gold_decisions = [{"question_id": "SQ-002", "decision_id": "DEC-209"}, {"question_id": "SQ-002", "decision_id": "DEC-210"}]
    gold_confidence = [{"question_id": "SQ-002", "expected_confidence": 0.86}]
    tables = locals()
    names = ["programs", "projects", "workstreams", "milestones", "status_snapshots", "risks", "issues", "dependencies", "decisions", "actions", "financials", "resources", "evidence_register", "documents", "document_elements", "doc_chunks", "row_narratives", "graph_edges"]
    for name in names:
        write_rows(out / f"{name}.parquet", tables[name])
        write_rows(DIRS["structured"] / f"{name}.parquet", tables[name])
    write_rows(DIRS["questions"] / f"{mode}_questions.csv", test_questions)
    write_rows(DIRS["gold"] / "gold_answers.parquet", gold_answers)
    write_rows(DIRS["gold"] / "gold_evidence.parquet", gold_evidence)
    write_rows(DIRS["gold"] / "gold_graph_paths.parquet", gold_graph_paths)
    write_rows(DIRS["gold"] / "gold_decisions.parquet", gold_decisions)
    write_rows(DIRS["gold"] / "gold_confidence.parquet", gold_confidence)
    manifest = {"mode": mode, "tables": {name: len(tables[name]) for name in names}, "questions": len(test_questions), "current_week": current_week, "prior_week": prior_week}
    write_json(out / "generation_report.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="smoke")
    parser.add_argument("--scale-factor", type=float, default=1.0)
    args = parser.parse_args()
    print(generate_synthetic_pm_universe(args.mode, args.scale_factor))


if __name__ == "__main__":
    main()

