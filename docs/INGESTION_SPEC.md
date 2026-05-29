# Ingestion Specification

Bulk uploads land under:

```text
C:/ai-smcp/data/inbox/<batch_id>/
```

Expected batch layout:

```text
batch_001/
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
```

The ingestion pipeline should:

1. Validate the manifest.
2. Compute file hashes.
3. Skip unchanged files.
4. Detect file type.
5. Extract text, tables, metadata, images, and communication threads.
6. OCR images or scanned documents where available.
7. Normalize content into document elements.
8. Create PM-aware chunks.
9. Create row narratives.
10. Generate embeddings using Ollama.
11. Build or update FAISS, keyword, and graph indexes.
12. Persist logs, errors, and index manifests.

Incremental rules:

- New file: parse, chunk, embed, index.
- Same hash and same versions: skip.
- Changed file: reprocess and replace active chunks.
- Parser version changed: reparse affected files.
- Chunker version changed: rechunk and re-embed.
- Embedding model changed: re-embed.
- Metadata-only change: update metadata without re-embedding when text is unchanged.
# Ingestion Spec

The current v1 parser supports `txt`, `csv`, and `json` artifacts from a batch layout:

```text
C:/ai-smcp/data/inbox/<batch_id>/
  manifest.jsonl
  files/...
```

Supported files are normalized into processed canonical tables under `C:/ai-smcp/data/processed`:

- `raw_files`
- `documents`
- `document_elements`
- `doc_chunks`
- `row_narratives`

Unsupported file types return recoverable ingestion errors and are not silently skipped.
