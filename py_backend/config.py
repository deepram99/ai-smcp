from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .paths import ROOT


def load_yaml(name: str) -> dict[str, Any]:
    """Load a YAML config with a tiny fallback parser if PyYAML is absent."""
    path = ROOT / "config" / name
    try:
        import yaml  # type: ignore

        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        data: dict[str, Any] = {}
        stack: list[tuple[int, dict[str, Any]]] = [(-1, data)]
        for raw in path.read_text(encoding="utf-8").splitlines():
            if not raw.strip() or raw.strip().startswith("#"):
                continue
            indent = len(raw) - len(raw.lstrip(" "))
            key, _, value = raw.strip().partition(":")
            while stack and indent <= stack[-1][0]:
                stack.pop()
            parent = stack[-1][1]
            if value.strip() == "":
                parent[key] = {}
                stack.append((indent, parent[key]))
            else:
                parent[key] = json.loads(value.strip()) if value.strip() in {"true", "false"} else value.strip()
        return data


def project_root() -> Path:
    return ROOT

