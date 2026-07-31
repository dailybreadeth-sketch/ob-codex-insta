"""Rebuildable JSONL metadata catalogs."""

import json
import os
from pathlib import Path
from typing import Sequence

from .metadata import iter_markdown, parse_document


def build_catalog(roots: Sequence[Path], output_path: Path) -> list[dict[str, object]]:
    catalog_root = Path(os.path.commonpath([str(root.resolve()) for root in roots]))
    records = []
    for path in sorted(iter_markdown(roots)):
        document = parse_document(path)
        records.append({"path": path.resolve().relative_to(catalog_root).as_posix(), "title": document.title, "type": document.doc_type, "status": document.status, "tags": list(document.tags), "updated": document.updated, "last_verified": document.last_verified})
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(".tmp")
    temporary.write_text("".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records), encoding="utf-8")
    temporary.replace(output_path)
    return records


def load_catalog(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
