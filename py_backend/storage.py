from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable


def write_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    """Write rows as parquet when possible, plus an inspection CSV sidecar."""
    path.parent.mkdir(parents=True, exist_ok=True)
    csv_path = path.with_suffix(".csv")
    if rows:
        fieldnames: list[str] = []
        for row in rows:
            for key in row.keys():
                if key not in fieldnames:
                    fieldnames.append(key)
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
    else:
        csv_path.write_text("", encoding="utf-8")
    try:
        import pandas as pd  # type: ignore

        pd.DataFrame(rows).to_parquet(path, index=False)
    except Exception as exc:
        path.with_suffix(".parquet.unavailable.txt").write_text(
            f"Parquet write unavailable: {exc}\nCSV sidecar written to {csv_path.name}\n",
            encoding="utf-8",
        )


def read_rows(path: Path) -> list[dict[str, Any]]:
    """Read parquet when available, otherwise CSV sidecar."""
    try:
        if path.exists():
            import pandas as pd  # type: ignore

            return pd.read_parquet(path).fillna("").to_dict("records")
    except Exception:
        pass
    csv_path = path.with_suffix(".csv")
    if not csv_path.exists():
        return []
    with csv_path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, default=str) + "\n")
