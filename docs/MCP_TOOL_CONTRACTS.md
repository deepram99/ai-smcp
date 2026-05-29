# MCP Tool Contracts

Required tools:

```text
generate_synthetic_pm_universe
generate_validation_cases
submit_ingestion_batch
get_ingestion_status
list_ingestion_errors
process_changed_files
rebuild_embeddings
rebuild_faiss_index
rebuild_keyword_index
rebuild_graph_index
build_pm_context_packet
retrieve_pm_evidence
expand_pm_graph
run_lazy_graph_expansion
fuse_results_rrf
rerank_evidence
build_evidence_ledger
generate_pm_answer
verify_pm_answer
ask_pm_tower
run_benchmark_suite
get_diagnostics
```

End-to-end tool: `ask_pm_tower`

Input:

```json
{
  "question": "Why is P200 red, what changed since last week, and what decisions are needed this week?",
  "selected_project_id": "P200",
  "selected_program_id": null,
  "selected_lens": "Executive Lens",
  "access_role": "steering_committee",
  "data_mode": "smoke",
  "benchmark_mode": true
}
```

Output:

```json
{
  "answer": "...",
  "context_packet": {},
  "evidence_ledger": [],
  "graph_paths": [],
  "retrieval_diagnostics": {},
  "performance": {},
  "verification": {},
  "benchmark_result": {}
}
```