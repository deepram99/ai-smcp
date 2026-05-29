# Architecture

```text
R/Shiny PM Tower UI
   â†“
PM Tower client/orchestrator
   â†“
MCP Server
   â†“
MCP Tools
      â”œâ”€â”€ synthetic data generation
      â”œâ”€â”€ validation truth generation
      â”œâ”€â”€ bulk ingestion
      â”œâ”€â”€ document parsing
      â”œâ”€â”€ chunking
      â”œâ”€â”€ Ollama embedding
      â”œâ”€â”€ FAISS indexing
      â”œâ”€â”€ keyword indexing
      â”œâ”€â”€ graph indexing
      â”œâ”€â”€ naive retrieval
      â”œâ”€â”€ dense retrieval
      â”œâ”€â”€ structured retrieval
      â”œâ”€â”€ graph retrieval
      â”œâ”€â”€ lazy graph expansion
      â”œâ”€â”€ RRF fusion
      â”œâ”€â”€ cross-encoder reranking
      â”œâ”€â”€ evidence ledger creation
      â”œâ”€â”€ Ollama answer generation
      â”œâ”€â”€ answer verification
      â””â”€â”€ benchmark validation
```

MCP is the control plane. R/Shiny is the user experience layer. Python handles indexing, retrieval, model calls, graph expansion, benchmarks, and MCP tools. Ollama and FAISS are local engines behind the MCP tools.