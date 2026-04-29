from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Iterable

from src.core.models import Opportunity


def ensure_runtime_dirs(base_dir: Path) -> dict[str, Path]:
    paths = {
        "reports": base_dir / "data" / "reports",
        "processed": base_dir / "data" / "processed",
        "history": base_dir / "data" / "history",
        "logs": base_dir / "data" / "logs",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def make_run_id() -> str:
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")


def save_csv(path: Path, opportunities: Iterable[Opportunity]) -> None:
    rows = [item.to_dict() for item in opportunities]
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def save_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")


def save_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def load_history(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
