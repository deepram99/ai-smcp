# Retrieval Pipeline

The smoke path runs keyword search, deterministic dense search, structured retrieval, graph expansion, RRF fusion, deterministic fallback reranking, evidence ledger construction, answer generation, and verification.

FAISS and Ollama are optional in v1. If unavailable, the platform logs clear fallback metadata and continues with deterministic local behavior.

