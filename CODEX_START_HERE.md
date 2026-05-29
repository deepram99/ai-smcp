# CODEX START HERE

You are working in:

```text
C:/ai-smcp
```

Your first task is to implement the project described in:

```text
C:/ai-smcp/docs/PM_Tower_MCP_Codex_Prompt_C_ai_smcp.md
```

Use MCP as the control plane. Build a local-first PM Tower stress-test platform with synthetic PM data generation, ingestion, indexing, retrieval, graph/lazy graph expansion, RRF, reranking, evidence ledger, Ollama generation, answer verification, benchmarks, and a minimal R/Shiny app.

Do not start with documentation only. Implement the smoke-mode end-to-end path first.

Initial end-to-end test question:

```text
Why is P200 red, what changed since last week, and what decisions are needed this week?
```

Expected smoke-mode anchor project:

```text
P200 - Helios Oracle ERP Close Automation
```

Expected connected projects:

```text
P100 - Data Center Exit
P300 - Finance Reporting Modernization
P400 - Identity Access Remediation
```

Expected blockers:

```text
journal approval API timeout
UAT reconciliation defects
test data refresh dependency from P100
IAM role-mapping dependency from P400
reporting validation dependency from P300
audit evidence gaps
budget variance from remediation work
```

When done, report:

1. Repository state inspected.
2. Files created or modified.
3. Setup commands.
4. Smoke data generation command.
5. Index build command.
6. MCP server start command.
7. Shiny app start command.
8. Smoke test results.
9. Known gaps and next steps.