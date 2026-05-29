from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mcp_server.tools.answer_tools import ask_pm_tower, generate_pm_answer, verify_pm_answer
from mcp_server.tools.benchmark_tools import run_benchmark_suite
from mcp_server.tools.diagnostics_tools import get_diagnostics
from mcp_server.tools.graph_tools import expand_pm_graph, run_lazy_graph_expansion
from mcp_server.tools.ingestion_tools import (
    get_ingestion_status,
    list_ingestion_errors,
    process_changed_files,
    rebuild_embeddings,
    rebuild_faiss_index,
    rebuild_graph_index,
    rebuild_keyword_index,
    submit_ingestion_batch,
)
from mcp_server.tools.retrieval_tools import (
    build_evidence_ledger,
    build_pm_context_packet,
    fuse_results_rrf,
    rerank_evidence,
    retrieve_pm_evidence,
)
from mcp_server.tools.synthetic_tools import generate_synthetic_pm_universe, generate_validation_cases

TOOLS: dict[str, Callable[..., Any]] = {
    "generate_synthetic_pm_universe": generate_synthetic_pm_universe,
    "generate_validation_cases": generate_validation_cases,
    "submit_ingestion_batch": submit_ingestion_batch,
    "get_ingestion_status": get_ingestion_status,
    "list_ingestion_errors": list_ingestion_errors,
    "process_changed_files": process_changed_files,
    "rebuild_embeddings": rebuild_embeddings,
    "rebuild_faiss_index": rebuild_faiss_index,
    "rebuild_keyword_index": rebuild_keyword_index,
    "rebuild_graph_index": rebuild_graph_index,
    "build_pm_context_packet": build_pm_context_packet,
    "retrieve_pm_evidence": retrieve_pm_evidence,
    "expand_pm_graph": expand_pm_graph,
    "run_lazy_graph_expansion": run_lazy_graph_expansion,
    "fuse_results_rrf": fuse_results_rrf,
    "rerank_evidence": rerank_evidence,
    "build_evidence_ledger": build_evidence_ledger,
    "generate_pm_answer": generate_pm_answer,
    "verify_pm_answer": verify_pm_answer,
    "ask_pm_tower": ask_pm_tower,
    "run_benchmark_suite": run_benchmark_suite,
    "get_diagnostics": get_diagnostics,
}


def call_tool(name: str, payload: dict[str, Any]) -> Any:
    if name not in TOOLS:
        raise KeyError(f"Unknown tool: {name}. Available: {', '.join(sorted(TOOLS))}")
    return TOOLS[name](**payload)


def main() -> None:
    parser = argparse.ArgumentParser(description="PM Tower MCP-style local tool runner")
    parser.add_argument("--tool", help="Tool name to invoke")
    parser.add_argument("--json", default="{}", help="JSON payload for tool")
    parser.add_argument("--json-file", help="Path to JSON payload for tool")
    parser.add_argument("--list-tools", action="store_true")
    args = parser.parse_args()
    if args.list_tools:
        print(json.dumps(sorted(TOOLS), indent=2))
        return
    if not args.tool:
        print("Local MCP-style runner ready. Use --list-tools or --tool ask_pm_tower --json '{...}'.", file=sys.stderr)
        return
    payload_text = Path(args.json_file).read_text(encoding="utf-8") if args.json_file else args.json
    result = call_tool(args.tool, json.loads(payload_text))
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
