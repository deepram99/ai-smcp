# Runbook

## 1. Create the workspace

Run the setup script from PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
.\Setup-AI-SMCP.ps1
```

To overwrite existing starter files:

```powershell
.\Setup-AI-SMCP.ps1 -Force
```

## 2. Give Codex the implementation prompt

Open:

```text
C:/ai-smcp/docs/PM_Tower_MCP_Codex_Prompt_C_ai_smcp.md
```

Paste that prompt into Codex.

## 3. Expected implementation path

Codex should implement the smoke-mode path first:

```text
synthetic data generation
gold truth generation
ingestion
chunking
Ollama embedding
FAISS indexing
keyword indexing
graph indexing
PM Context Packet
retrieval
RRF
lazy graph
reranking
evidence ledger
answer generation
answer verification
benchmark harness
MCP tools
minimal Shiny app
```

## 4. Useful local commands after Codex implementation

These commands are expected patterns. Exact commands may change depending on the implementation Codex creates.

```powershell
cd C:\ai-smcp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Ollama model setup:

```powershell
ollama pull bge-m3
ollama pull llama3.1
```

Possible smoke data command:

```powershell
python .\py_backend\synthetic_generator.py --mode smoke
```

Possible index build command:

```powershell
python .\py_backend\faiss_index.py --mode smoke
```

Possible MCP server command:

```powershell
python .\mcp_server\server.py
```

Possible Shiny app command:

```powershell
Rscript -e "shiny::runApp('C:/ai-smcp/app', host='127.0.0.1', port=3838)"
```

## 5. First validation question

```text
Why is P200 red, what changed since last week, and what decisions are needed this week?
```
# Runbook

## Setup

```powershell
cd C:/ai-smcp
python -m pip install pandas pyarrow pyyaml pytest
# Optional native vector/model support:
python -m pip install faiss-cpu
ollama pull bge-m3
ollama pull llama3.1
```

## Generate smoke data

```powershell
cd C:/ai-smcp
python -m py_backend.synthetic_generator --mode smoke
```

## Build indexes

```powershell
cd C:/ai-smcp
python mcp_server/server.py --tool rebuild_faiss_index --json "{\"mode\":\"smoke\"}"
```

## Ask the PM Tower

```powershell
cd C:/ai-smcp
python mcp_server/server.py --tool ask_pm_tower --json "{\"question\":\"Why is P200 red, what changed since last week, and what decisions are needed this week?\",\"access_role\":\"restricted\",\"data_mode\":\"smoke\",\"benchmark_mode\":true}"
```

## Ingest real smoke artifacts

The sample real-artifact batch includes `txt`, `csv`, and `json` files:

```powershell
cd C:/ai-smcp
python mcp_server/server.py --tool submit_ingestion_batch --json "{\"batch_path\":\"C:/ai-smcp/data/inbox/batch_real_smoke\",\"data_mode\":\"smoke\"}"
```

Running the same command again should report unchanged-file skips.

## Run benchmark

```powershell
cd C:/ai-smcp
python -m py_backend.benchmark --mode smoke
```

## Start local MCP-style runner

```powershell
cd C:/ai-smcp
python mcp_server/server.py --list-tools
```

## Start Shiny

```powershell
Rscript -e "shiny::runApp('C:/ai-smcp/app', host='127.0.0.1', port=3838)"
```
