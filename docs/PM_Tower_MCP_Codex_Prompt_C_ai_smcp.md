# Codex Prompt: MCP-Driven Local-First PM Tower Stress-Test Platform

**Project root:** `C:/ai-smcp`

You are Codex acting as a senior full-stack AI systems engineer. Build the first working implementation of a local-first, MCP-driven PM Tower stress-test platform under the Windows root folder:

```text
C:/ai-smcp
```

Do not treat this as a toy RAG demo. Treat it as the foundation for a serious PM intelligence platform that can ingest diverse project artifacts, synthetically engineer realistic PM data, incrementally embed and index it, retrieve evidence through multiple retrieval strategies, generate grounded answers using local Ollama models, and validate answers against known synthetic truth.

The platform must be local-first, auditable, modular, and testable. Use MCP as the control plane. R/Shiny is the user experience layer. Python handles backend services where appropriate, especially parsing, embeddings, FAISS, cross-encoder reranking, graph expansion, and MCP tooling. Ollama provides local embeddings, local generation, and optional answer verification. FAISS provides dense vector search. The system must also support naive keyword search, structured retrieval, graph retrieval, lazy graph expansion, Reciprocal Rank Fusion, cross-encoder reranking, evidence ledger creation, diagnostics, and benchmark validation.

---

## 1. Primary Objective

Build a complete but pragmatic v1 implementation that proves the end-to-end PM Tower flow:

1. Generate realistic synthetic PM data.
2. Generate validation truth and benchmark questions.
3. Ingest documents and structured artifacts in batch form.
4. Incrementally parse, chunk, embed, and index only changed content.
5. Build FAISS, keyword, structured, and graph indexes.
6. Retrieve evidence using naive, dense, structured, graph, and lazy graph retrieval.
7. Fuse retrieval outputs using Reciprocal Rank Fusion.
8. Rerank evidence using a cross-encoder interface.
9. Build an evidence ledger.
10. Generate a grounded PM answer using Ollama.
11. Verify the answer against the evidence ledger.
12. Validate against synthetic gold truth.
13. Expose all major capabilities through MCP tools.
14. Provide a minimal R/Shiny interface for running data generation, ingestion, retrieval, question answering, diagnostics, and benchmarks.

---

## 2. Required Repository Root

Use this exact root:

```text
C:/ai-smcp
```

Before changing files, inspect the existing repository under `C:/ai-smcp`.

Preserve existing work. Do not delete or overwrite important files unless explicitly necessary. If a file already exists, update it carefully. If the repository is empty or incomplete, create the structure below.

---

## 3. Target Folder Structure

Create or update this structure:

```text
C:/ai-smcp/
  app/
    app.R
    global.R
    ui/
    server/
    modules/

  R/
    config.R
    mcp_client.R
    context_packet.R
    retrieval_policy.R
    retrieve_naive.R
    retrieve_structured.R
    retrieve_graph.R
    rrf_fusion.R
    evidence_ledger.R
    answer_build.R
    diagnostics.R

  mcp_server/
    server.py
    tools/
      synthetic_tools.py
      ingestion_tools.py
      retrieval_tools.py
      graph_tools.py
      answer_tools.py
      benchmark_tools.py
      diagnostics_tools.py
    config/
      mcp_config.yaml

  py_backend/
    config.py
    paths.py
    synthetic_generator.py
    validation_generator.py
    parse_documents.py
    chunk_documents.py
    embed_ollama.py
    faiss_index.py
    faiss_search.py
    keyword_index.py
    structured_retrieval.py
    graph_index.py
    graph_expand.py
    lazy_graph_expand.py
    rrf.py
    cross_encoder_rerank.py
    evidence_ledger.py
    answer_ollama.py
    verify_answer.py
    benchmark.py
    diagnostics.py

  config/
    app_config.yaml
    models.yaml
    ingestion.yaml
    retrieval.yaml
    synthetic.yaml
    benchmark.yaml

  data/
    inbox/
    raw/
      files/
    processed/
    structured/
    synthetic/
      smoke/
      scenario/
      stress/

  indexes/
    faiss/
    keyword/
    graph/
    manifests/

  objects/
    images/
      original/
      normalized/
      thumbnails/
    ocr/
    extracted_tables/
    extracted_html/

  logs/
    ingestion/
    retrieval/
    mcp/
    app/
    benchmark/

  cache/
    embeddings/
    summaries/
    rerank/

  tests/
    test_questions/
    gold/
    unit/
    integration/

  docs/
    PM_TOWER_PROPOSAL.md
    ARCHITECTURE.md
    INGESTION_SPEC.md
    SYNTHETIC_DATA_SPEC.md
    MCP_TOOL_CONTRACTS.md
    DATA_DICTIONARY.md
    RETRIEVAL_PIPELINE.md
    BENCHMARK_SPEC.md
    RUNBOOK.md
```

---

## 4. Product Concept

Build a local-first, MCP-driven PM Tower stress-test platform that can synthetically generate realistic PM data, ingest diverse project artifacts in bulk, incrementally embed and index them, retrieve evidence using the full Tower stack, generate grounded answers with Ollama, and validate those answers against known synthetic truth.

The system should answer simple questions such as:

```text
Who is the PM for P200?
What is the current status of P200?
Which projects are red this week?
```

It should also answer complex questions such as:

```text
Why is P200 red, what changed since last week, and what decisions are needed this week?

Which green projects probably should be amber or red based on hidden risk signals?

Across the portfolio, which dependency clusters could create cascading delay within the next 45 days?

Which executive decisions, if delayed by one week, would create the largest downstream schedule exposure?

Find contradictions between status reports, issue logs, email threads, and dependency evidence.

Build a recovery-priority ranking across the portfolio using schedule exposure, budget variance, dependency centrality, executive decision age, and evidence strength.
```

---

## 5. Important Architectural Principle

The app should not merely answer questions. It must prove why an answer is trustworthy.

Every answer should include:

```text
evidence IDs
source document IDs
source chunk IDs
source table and row IDs where applicable
graph paths where applicable
retrieval diagnostics
evidence freshness
answer confidence
unsupported-claim checks
benchmark validation result when a gold answer exists
```

---

## 6. Data Modes

Implement three synthetic data modes.

### 6.1 Smoke Mode

Purpose: fast local validation.

Suggested scale:

```text
10 programs/projects total or fewer
500 to 1,500 chunks
enough relationships to validate end-to-end behavior
```

### 6.2 Scenario Mode

Purpose: realistic PM reasoning tests.

Suggested scale:

```text
50 to 150 projects
10,000 to 50,000 chunks
many controlled scenarios and contradictions
```

### 6.3 Stress Mode

Purpose: scale, latency, graph, retrieval, and answer-quality testing.

Suggested scale:

```text
500 to 2,000 projects
100,000 to 250,000+ chunks
large graph with cross-program dependencies
```

The implementation should let the user choose data mode from config and from the Shiny app. If full stress generation would be too slow on a local machine, support configurable scale factors.

---

## 7. Synthetic PM Data Model

Create a thin but stable schema. Do not overcomplicate the schema. Generate richness through volume, realistic relationships, dates, contradictions, severity, confidence, and evidence strength.

Required structured tables:

```text
programs
projects
workstreams
milestones
status_snapshots
risks
issues
dependencies
decisions
actions
financials
resources
evidence_register
documents
document_elements
doc_chunks
row_narratives
graph_edges
test_questions
gold_answers
gold_evidence
gold_graph_paths
gold_decisions
gold_confidence
```

Preferred storage:

```text
Parquet for generated and processed data.
CSV export option for inspection.
SQLite or DuckDB for local structured query convenience if useful.
FAISS persisted index for dense retrieval.
SQLite FTS5 or simple local keyword index for v1 keyword retrieval.
Parquet edge table for graph; use networkx or igraph for traversal.
```

---

## 8. Synthetic Scenario Families

The synthetic generator must deliberately create realistic PM conditions, including:

```text
red project with obvious blockers
green project with hidden risk
amber project recovering
budget overrun without schedule slip
schedule slip without budget overrun
critical dependency chain across several projects
stale status report
conflicting status report and issue log
email or Slack thread that contradicts formal status
executive decision delayed beyond threshold
audit evidence gap
resource bottleneck across unrelated programs
vendor delivery failure
cloud migration dependency affecting ERP close
cybersecurity remediation blocking go-live
Oracle ERP close automation issue
IAM role-mapping blocker
test data refresh blocker
UAT defect burn-down problem
reporting validation dependency
compliance sign-off delay
weak evidence with low confidence
duplicate issues with different wording
similar project names creating ambiguity
ambiguous owners
closed issue still referenced by open risk
dependency required-by date already missed
green status masking red evidence signals
```

---

## 9. Anchor Story for Smoke Mode

Use a realistic connected story around:

```text
Program:
Apex Global Finance Transformation

Anchor Project:
P200 - Helios Oracle ERP Close Automation

Connected Projects:
P100 - Data Center Exit
P300 - Finance Reporting Modernization
P400 - Identity Access Remediation
```

P200 should be red due to connected blockers:

```text
journal approval API timeout
UAT reconciliation defects
test data refresh dependency from P100
IAM role-mapping dependency from P400
reporting validation dependency from P300
audit evidence gaps
budget variance from remediation work
```

In smoke mode, ensure there is a known graph trail:

```text
P200 -> issue I-203 -> milestone M-207
P200 -> dependency D-104 -> P400
I-203 -> decision DEC-209
I-203 -> evidence EV-221
D-104 -> evidence EV-219
P200 -> status snapshot latest
P200 -> prior status snapshot
P200 -> financial variance
P200 -> action recovery item
```

---

## 10. Validation Truth

The synthetic generator must produce gold truth while generating data. It is not enough to generate fake rows. The platform must know the expected answer, evidence, graph path, decisions, and confidence for selected benchmark questions.

Generate:

```text
C:/ai-smcp/tests/test_questions/smoke_questions.csv
C:/ai-smcp/tests/test_questions/scenario_questions.csv
C:/ai-smcp/tests/test_questions/stress_questions.csv
C:/ai-smcp/tests/gold/gold_answers.parquet
C:/ai-smcp/tests/gold/gold_evidence.parquet
C:/ai-smcp/tests/gold/gold_graph_paths.parquet
C:/ai-smcp/tests/gold/gold_decisions.parquet
C:/ai-smcp/tests/gold/gold_confidence.parquet
```

Each test question should include:

```text
question_id
question_text
complexity_level
expected_intent
project_scope
program_scope
time_window
required_retrievers
expected_answer_type
gold_answer_summary
required_evidence_ids
required_graph_paths
expected_confidence
grading_notes
```

Complexity levels:

```text
Level 1: simple factual lookup
Level 2: simple semantic search
Level 3: status/trend/change analysis
Level 4: cross-project dependency reasoning
Level 5: executive synthesis
Level 6: humanly difficult portfolio synthesis
```

---

## 11. Bulk Ingestion Requirements

Support ingestion from:

```text
C:/ai-smcp/data/inbox/<batch_id>/
```

Each batch should support:

```text
manifest.jsonl
files/...
```

Expected batch layout:

```text
C:/ai-smcp/data/inbox/batch_001/
  manifest.jsonl
  files/
    P200/
      status/
      risks/
      issues/
      decisions/
      decks/
      emails/
      slack/
      teams/
      images/
    P300/
    P400/
```

`manifest.jsonl` fields should include:

```text
source_file_id
relative_path
project_id
program_id
artifact_type
source_system
created_by
created_at
reporting_week
confidentiality
access_scope
linked_project_ids
linked_issue_ids
linked_decision_ids
authoritative_flag
```

Supported artifact categories:

```text
PDF
TXT
CSV
JSON
HTML
DOCX
DOC if feasible
PPTX
PPT if feasible
XLSX
XLS if feasible
ODT/ODS/ODP if feasible
EML
MSG if feasible
MBOX if feasible
Slack export JSON
Teams export JSON or HTML
PNG/JPG/TIFF
scanned PDFs
screenshots
diagrams
meeting transcripts
status decks
risk registers
issue logs
decision logs
```

If a parser is not yet implemented for a file type, create a clean adapter interface and mark that file as unsupported with a recoverable ingestion error. Do not silently skip files.

---

## 12. Ingestion Pipeline

Implement an incremental pipeline:

```text
1. Receive or discover batch.
2. Validate manifest and file paths.
3. Compute file fingerprints.
4. Skip files already processed and unchanged.
5. Detect file type.
6. Extract text, metadata, tables, images, and structure.
7. OCR images and scanned PDFs where OCR is available; otherwise create placeholder status.
8. Normalize extracted material into document_elements.
9. Create PM-aware chunks.
10. Create row narratives from structured tables.
11. Generate embeddings through Ollama.
12. Add vectors to FAISS.
13. Build or update keyword index.
14. Build or update graph index.
15. Persist metadata, processing status, errors, and index manifests.
16. Return ingestion report.
```

---

## 13. Incremental Processing

Every file, chunk, embedding, and index should be version-aware.

Use fingerprints based on:

```text
file sha256 hash
file size
modified timestamp
parser version
chunker version
embedding model name
embedding model version or tag
chunking configuration
```

Rules:

```text
New file: parse, chunk, embed, index.
Same hash and same processing versions: skip.
File changed: reparse, rechunk, re-embed, replace old active chunks.
Parser version changed: reparse affected files.
Chunker version changed: rechunk and re-embed affected chunks.
Embedding model changed: re-embed affected chunks.
Metadata-only change: update metadata without re-embedding if text is unchanged.
Deleted source file: mark inactive; do not physically delete immediately.
```

---

## 14. Canonical Internal Tables

### 14.1 raw_files

```text
raw_file_id
batch_id
tenant_id
source_system
source_uri
relative_path
file_name
file_extension
mime_type
file_size_bytes
sha256_hash
modified_at
ingested_at
parser_status
parser_name
parser_version
active_flag
```

### 14.2 documents

```text
doc_id
raw_file_id
project_id
program_id
artifact_type
title
author
created_at
reporting_week
source_system
confidentiality
access_scope
authoritative_flag
document_status
active_flag
```

### 14.3 document_elements

```text
element_id
doc_id
element_type
page_number
slide_number
sheet_name
row_number
section_title
text
image_path
table_json
bbox_json
element_order
```

### 14.4 doc_chunks

```text
chunk_id
doc_id
project_id
program_id
artifact_type
pm_domain
workstream
chunk_text
chunk_summary
chunk_order
token_count
date_effective
reporting_week
status_color
risk_level
issue_severity
evidence_strength
confidentiality
access_scope
active_flag
```

### 14.5 embeddings

```text
embedding_id
chunk_id
embedding_model
embedding_model_version
embedding_dim
embedding_hash
vector_store
faiss_index_id
created_at
active_flag
```

### 14.6 index_manifest

```text
index_id
index_type
index_name
embedding_model
source_batch_id
chunk_count
created_at
updated_at
index_path
is_active
```

---

## 15. Image Handling

For images, screenshots, diagrams, and scanned pages:

```text
store original
store normalized image
store thumbnail
store OCR text if available
store generated or placeholder image caption
link image back to document element and chunk
embed OCR/caption text in v1
do not require multimodal vector embeddings in v1
```

---

## 16. Email, Slack, and Teams

Normalize communication artifacts into conversation records.

Email fields:

```text
message_id
thread_id
from
to
cc
sent_at
subject
body_text
attachments
project_id
linked_issue_id
linked_decision_id
```

Slack/Teams fields:

```text
workspace_or_team
channel
thread_id
message_id
sender
sent_at
message_text
mentions
reactions
attachments
linked_project_id
```

Create chunkable summaries for long threads and retain individual messages for evidence.

---

## 17. Local Model Configuration

Use Ollama as the default local provider.

Config files should allow:

```text
embedding_provider: ollama
embedding_model: bge-m3 by default
alternate embedding models: nomic-embed-text, mxbai-embed-large
generator_provider: ollama
generator_model: configurable, default to llama3.1 or a locally available model
judge_provider: ollama
judge_model: configurable, default to same as generator if no separate model exists
```

Do not hardcode a model that may not exist locally. Implement model availability checks. If the model is missing, return a clear error with suggested `ollama pull` command, but do not crash the whole app.

Ollama embedding interface:

Implement a Python client and optional R wrapper for:

```text
/api/embed for embeddings
/api/generate or /api/chat for answer generation depending on implementation choice
```

The embedding client should support:

```text
single text
batch text
retries
timeout
error logging
cache by text hash + model name
```

---

## 18. FAISS Requirements

Implement:

```text
create index
add embeddings
save index
load index
search index
metadata sidecar
active/inactive filtering through metadata
rebuild index from active embeddings
index manifest updates
```

For v1, it is acceptable to rebuild FAISS after batch ingestion if incremental FAISS deletion is complex, but the code should preserve manifest logic and clearly separate changed chunks from active chunks.

---

## 19. Keyword Retrieval

Implement a naive keyword retriever at minimum. Prefer SQLite FTS5 if practical.

It should search:

```text
doc_chunks
row_narratives
document titles
issue titles
risk titles
decision titles
dependency descriptions
```

---

## 20. Dense Retrieval

Use FAISS over:

```text
doc_chunks
row_narratives
```

---

## 21. Metadata Filtering

All retrieval methods must support filters such as:

```text
project_id
program_id
artifact_type
reporting_week
status_color
risk_level
issue_severity
confidentiality
access_scope
active_flag
authoritative_flag
date_effective range
```

---

## 22. Access Control

Even synthetic data must include access scope and confidentiality. Retrieval must not return evidence outside the requested access scope.

Implement at least a simple role/access filter:

```text
public
internal
pm_leadership
steering_committee
restricted
```

---

## 23. Structured Retrieval

Implement direct table retrieval for:

```text
projects
milestones
status_snapshots
risks
issues
dependencies
decisions
actions
financials
evidence_register
```

---

## 24. Graph Retrieval

Use `graph_edges` with fields:

```text
edge_id
source_node_id
source_node_type
target_node_id
target_node_type
relationship_type
project_id
program_id
weight
confidence
evidence_id
active_flag
```

Relationship types should include:

```text
belongs_to
impacts
blocks
depends_on
requires_decision
supported_by_evidence
owns
mitigates
escalates_to
contradicts
duplicates
supersedes
references
part_of
affects_milestone
affects_budget
affects_schedule
```

Implement:

```text
graph index load
neighbor expansion
shortest path between nodes
subgraph extraction
max-hop control
relationship type filter
confidence filter
lazy graph expansion seeded by top retrieved evidence
```

---

## 25. Lazy Graph Expansion

Do not expand the entire graph for every query.

Use lazy graph expansion:

```text
1. Retrieve initial top evidence through keyword/dense/structured retrieval.
2. Extract seed nodes from top evidence.
3. Expand only those nodes up to configured hops.
4. Add graph candidates back into the candidate pool.
5. Fuse and rerank.
```

---

## 26. Reciprocal Rank Fusion

Implement Reciprocal Rank Fusion over:

```text
keyword results
dense FAISS results
structured results
graph results
lazy graph results
```

Make RRF parameter `k` configurable. Return diagnostics showing each retrieverâ€™s contribution.

---

## 27. Cross-Encoder Reranking

Implement a reranker interface.

If a local cross-encoder model is available, use it.

If not, implement a deterministic fallback reranker that combines:

```text
semantic score
metadata score
recency score
evidence strength
graph proximity
```

Do not pretend that fallback is a real cross-encoder. Clearly log which reranker was used.

---

## 28. Evidence Ledger

After reranking, build an evidence ledger with:

```text
evidence_item_id
source_type
source_table
source_id
doc_id
chunk_id
project_id
program_id
artifact_type
claim_supported
evidence_text
evidence_strength
recency
retrieval_sources
keyword_rank
dense_rank
structured_rank
graph_rank
rrf_score
rerank_score
graph_distance
graph_path
used_in_answer
citation_label
```

---

## 29. PM Context Packet

Before retrieval, build a PM Context Packet from the user question and UI context.

Fields:

```text
question
intent
project_id
project_name
program_id
lens
time_window
artifact_types
severity_filter
include_dependencies
graph_hops
answer_style
access_role
metadata_filters
retrieval_policy
```

Intent examples:

```text
project_lookup
project_health
root_cause_analysis
status_delta
dependency_analysis
decision_support
recovery_assessment
contradiction_detection
hidden_risk_detection
portfolio_synthesis
benchmark_question
```

PM lenses:

```text
Executive Lens
Delivery Risk Lens
Financial Exposure Lens
Dependency Lens
Decision History Lens
Audit Evidence Lens
Steering Committee Lens
Recovery Plan Lens
```

---

## 30. Answer Generation

Use Ollama to generate the final answer from the evidence ledger only.

The answer prompt must instruct the model:

```text
Answer only from provided evidence.
Do not invent owners, dates, milestones, risks, decisions, or financials.
Separate confirmed facts from inferred implications.
Cite evidence IDs.
If evidence is insufficient, say so.
Mention contradictions and stale evidence.
Include confidence.
Include recommended decisions or actions when the intent requires it.
```

---

## 31. Answer Verification

Implement a verifier that checks:

```text
every major claim has supporting evidence
citations exist
no unsupported owner/date/amount/status is invented
answer does not ignore strong contradictory evidence
confidence is appropriate
required gold evidence is present when benchmark mode is active
```

Verifier may use Ollama or a deterministic validator.

Return:

```text
verdict: supported, partially_supported, unsupported
unsupported_claims
missing_citations
contradiction_notes
confidence_assessment
benchmark_match if applicable
```

---

## 32. Benchmark Harness

Implement benchmark execution over generated test questions.

Retrieval metrics:

```text
Recall@10
Recall@25
Precision@10
MRR
NDCG if practical
graph path recall
metadata filter accuracy
retriever contribution counts
cross-encoder lift
```

Answer quality metrics:

```text
required fact coverage
required evidence coverage
unsupported claim count
citation accuracy
contradiction detection rate
stale-data detection rate
decision completeness
dependency impact accuracy
confidence calibration
```

Performance metrics:

```text
keyword retrieval ms
FAISS retrieval ms
structured retrieval ms
graph expansion ms
lazy graph ms
RRF ms
rerank ms
Ollama generation ms
verification ms
total MCP response ms
memory footprint if practical
index size
embedding count
skipped unchanged file count
failed file count
```

---

## 33. MCP Server

MCP is the control plane. Expose business-level tools, not only low-level primitives.

Required MCP tools:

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

`ask_pm_tower` should be the end-to-end tool.

Input:

```text
question
selected_project_id optional
selected_program_id optional
selected_lens optional
access_role
data_mode
benchmark_mode boolean
```

Output:

```text
answer
context_packet
evidence_ledger
graph_paths
retrieval_diagnostics
performance
verification
benchmark_result if applicable
```

---

## 34. R/Shiny App

Build a minimal but useful app.

Required tabs:

```text
1. Executive Overview
2. Synthetic Data Generator
3. Ingestion
4. Indexes
5. PM Copilot
6. Evidence Explorer
7. Dependency Graph
8. Benchmarks
9. Diagnostics
```

PM Copilot tab:

```text
question input
project selector
program selector
lens selector
access role selector
run button
answer output
evidence ledger table
graph path output
diagnostics panel
verification panel
```

Synthetic Data Generator tab:

```text
choose mode: smoke/scenario/stress
choose scale factor
generate button
output row counts
output generated benchmark question counts
```

Ingestion tab:

```text
batch path input
submit ingestion button
status table
errors table
skipped unchanged file count
```

Indexes tab:

```text
build/rebuild FAISS
build/rebuild keyword
build/rebuild graph
show index manifest
```

Benchmarks tab:

```text
choose benchmark set
run benchmark
show metrics
show failed questions
show retrieval and answer quality metrics
```

Diagnostics tab:

```text
logs
latency
model availability
index sizes
data counts
failed files
unsupported claims
retrieval contribution distribution
```

---

## 35. Configuration Files

Create YAML files.

### 35.1 config/app_config.yaml

```yaml
project:
  name: ai-smcp
  root: C:/ai-smcp

defaults:
  data_mode: smoke
  access_role: steering_committee

paths:
  inbox: C:/ai-smcp/data/inbox
  raw: C:/ai-smcp/data/raw
  processed: C:/ai-smcp/data/processed
  structured: C:/ai-smcp/data/structured
  synthetic: C:/ai-smcp/data/synthetic
  faiss_indexes: C:/ai-smcp/indexes/faiss
  keyword_indexes: C:/ai-smcp/indexes/keyword
  graph_indexes: C:/ai-smcp/indexes/graph
  index_manifests: C:/ai-smcp/indexes/manifests
  logs: C:/ai-smcp/logs
  cache: C:/ai-smcp/cache
  objects: C:/ai-smcp/objects
```

### 35.2 config/models.yaml

```yaml
ollama:
  base_url: http://localhost:11434
  timeout_seconds: 120

embedding:
  provider: ollama
  model: bge-m3
  alternates:
    - nomic-embed-text
    - mxbai-embed-large
  batch_size: 32
  cache_enabled: true

generation:
  provider: ollama
  model: llama3.1
  temperature: 0.1

judge:
  provider: ollama
  model: llama3.1
  temperature: 0.0
```

### 35.3 config/ingestion.yaml

```yaml
chunking:
  chunk_size_tokens: 600
  chunk_overlap_tokens: 100

processing:
  skip_unchanged_files: true
  store_original_files: true
  generate_thumbnails: true
  run_ocr: true
  rebuild_indexes_after_batch: true

versions:
  parser_version: v1
  chunker_version: v1

supported_file_types:
  - pdf
  - txt
  - csv
  - json
  - html
  - docx
  - pptx
  - xlsx
  - eml
  - png
  - jpg
  - jpeg
  - tif
  - tiff
```

### 35.4 config/retrieval.yaml

```yaml
retrieval:
  use_naive: true
  use_dense_faiss: true
  use_structured: true
  use_graph: true
  use_lazy_graph: true
  use_rrf: true
  use_cross_encoder: true

top_k:
  dense: 50
  keyword: 50
  structured: 50
  graph: 50
  rrf: 40
  rerank: 12
  answer_evidence: 8

rrf:
  k: 60

graph:
  initial_hops: 1
  lazy_hops: 2
  max_nodes: 200
```

### 35.5 config/synthetic.yaml

```yaml
mode: smoke
random_seed: 42

smoke:
  programs: 3
  projects_per_program: 4
  reporting_weeks: 8
  chunks_target: 1000

scenario:
  programs: 10
  projects_per_program: 10
  reporting_weeks: 26
  chunks_target: 25000

stress:
  programs: 10
  projects_per_program: 100
  reporting_weeks: 26
  chunks_target: 250000

imperfections:
  stale_status_rate: 0.10
  contradiction_rate: 0.08
  missing_owner_rate: 0.05
  duplicate_issue_rate: 0.07
  hidden_risk_rate: 0.12
  weak_evidence_rate: 0.15
```

### 35.6 config/benchmark.yaml

```yaml
benchmark:
  default_set: smoke
  pass_thresholds:
    recall_at_10: 0.70
    evidence_coverage: 0.70
    unsupported_claims_max: 0
    citation_accuracy: 0.90
  timeout_thresholds_ms:
    smoke_question_total: 15000
    faiss_search: 1000
    keyword_search: 1000
    graph_expansion: 3000
```

---

## 36. Documentation

Create useful docs:

```text
PM_TOWER_PROPOSAL.md
ARCHITECTURE.md
INGESTION_SPEC.md
SYNTHETIC_DATA_SPEC.md
MCP_TOOL_CONTRACTS.md
DATA_DICTIONARY.md
RETRIEVAL_PIPELINE.md
BENCHMARK_SPEC.md
RUNBOOK.md
```

---

## 37. Implementation Expectations

Follow these rules:

```text
Prefer clear, maintainable code over clever code.
Include type hints in Python.
Include docstrings for public functions.
Include meaningful logging.
Include recoverable errors.
Include unit tests for key functions.
Include integration tests for smoke mode.
Do not fake success.
If a dependency is missing, return a clear setup message.
If Ollama is unavailable, mark model-dependent steps unavailable but allow synthetic data generation and deterministic retrieval tests to run.
If FAISS is unavailable, provide clear installation guidance and allow keyword/structured/graph retrieval to run.
Do not require cloud services.
Do not use secrets in code.
Do not commit API keys.
Keep paths configurable.
Use Windows-compatible paths.
```

---

## 38. Minimum Viable Acceptance Criteria

1. Running the synthetic generator in smoke mode creates structured data, documents, chunks, row narratives, graph edges, test questions, and gold truth under `C:/ai-smcp/data/synthetic/smoke` and `C:/ai-smcp/tests`.
2. Running ingestion on the smoke dataset creates processed tables and logs.
3. Running embedding/index build creates or updates FAISS, keyword, and graph indexes, or produces clear actionable errors if dependencies are unavailable.
4. `ask_pm_tower` can answer:

```text
Why is P200 red, what changed since last week, and what decisions are needed this week?
```

5. The answer includes evidence IDs, graph paths, confidence, and verification result.
6. The benchmark harness can run smoke questions and produce retrieval, answer-quality, and latency metrics.
7. The Shiny app can call the MCP tools or their local wrappers to generate data, ingest, index, ask questions, and display diagnostics.
8. Incremental processing skips unchanged files and reports skipped counts.
9. Access scope filtering prevents restricted evidence from being returned to lower access roles.
10. Documentation explains how to run everything from a fresh machine.

---

## 39. Development Sequence

Proceed in this order:

```text
Phase 1: Inspect repository and create missing structure.
Phase 2: Create config files and path utilities.
Phase 3: Implement synthetic data generator and validation truth generator.
Phase 4: Implement row narratives and graph edges.
Phase 5: Implement ingestion skeleton and manifest validation.
Phase 6: Implement chunking and processed canonical tables.
Phase 7: Implement Ollama embedding client with cache and graceful failure.
Phase 8: Implement FAISS index build/search with metadata sidecar.
Phase 9: Implement keyword, structured, and graph retrieval.
Phase 10: Implement lazy graph expansion.
Phase 11: Implement RRF fusion.
Phase 12: Implement reranker interface and deterministic fallback.
Phase 13: Implement evidence ledger.
Phase 14: Implement Ollama answer generation and deterministic fallback summary.
Phase 15: Implement answer verifier.
Phase 16: Implement benchmark harness.
Phase 17: Implement MCP tools.
Phase 18: Implement minimal R/Shiny app.
Phase 19: Add tests and docs.
Phase 20: Run smoke benchmark and fix failures.
```

---

## 40. Initial End-to-End Test Question

Use this as the first end-to-end validation:

```text
Why is P200 red, what changed since last week, and what decisions are needed this week?
```

Expected behavior:

The answer should identify the main P200 blockers:

```text
journal approval API timeout
UAT reconciliation defects
IAM role-mapping dependency from P400
test data refresh dependency from P100
reporting validation dependency from P300
audit evidence gap
budget variance from remediation
```

The answer should:

```text
compare current and prior reporting week
identify decisions needed this week
cite evidence IDs and graph paths
state confidence
flag unsupported claims if any
```

---

## 41. Required Output from Codex

When done, report:

```text
1. Summary of inspected repository state.
2. Files created or modified.
3. Commands needed to set up dependencies.
4. Commands needed to generate smoke data.
5. Commands needed to build indexes.
6. Commands needed to start MCP server.
7. Commands needed to start Shiny app.
8. Smoke test results if runnable.
9. Known gaps and next steps.
```

---

## 42. Practical Constraint

Do not stop after writing only documentation. Implement the working smoke-mode path first. If full implementation is too large for one pass, prioritize the end-to-end smoke flow and leave clear TODOs for scenario and stress scale.

Recommended implementation priority:

```text
1. Python-first MCP backend and indexing.
2. R/Shiny as UX/client layer.
3. Local-first Ollama and FAISS integrations with graceful fallbacks.
4. Synthetic generation plus gold validation truth as the first proof point.
```