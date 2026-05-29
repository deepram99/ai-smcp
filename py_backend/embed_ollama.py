from __future__ import annotations

import hashlib
import json
import urllib.request
from typing import Any

from .config import load_yaml
from .paths import DIRS
from .retrieval_core import stable_vector
from .storage import read_json, write_json


def embed_text(text: str, model: str | None = None) -> dict[str, Any]:
    """Embed text with Ollama when available, otherwise deterministic local vector."""
    cfg = load_yaml("models.yaml")
    model = model or cfg.get("embedding", {}).get("model", "bge-m3")
    key = hashlib.sha256((model + "\n" + text).encode("utf-8")).hexdigest()
    cache_path = DIRS["cache"] / "embeddings" / f"{key}.json"
    cached = read_json(cache_path)
    if cached:
        return cached
    base = cfg.get("ollama", {}).get("base_url", "http://localhost:11434")
    try:
        payload = json.dumps({"model": model, "input": text}).encode("utf-8")
        req = urllib.request.Request(f"{base}/api/embed", data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        vector = body.get("embeddings", [[None]])[0]
        result = {"provider": "ollama", "model": model, "vector": vector, "available": True}
    except Exception as exc:
        result = {"provider": "deterministic_fallback", "model": "hash-vector-128", "vector": stable_vector(text), "available": False, "error": f"Ollama embedding unavailable. Try: ollama pull {model}. Detail: {exc}"}
    write_json(cache_path, result)
    return result


def rebuild_embeddings(mode: str = "smoke") -> dict[str, Any]:
    from .retrieval_core import build_indexes

    return build_indexes(mode)

