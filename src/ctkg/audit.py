from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ctkg.models import AuditRecord


def surface_hash(surface: str) -> str:
    return hashlib.sha256(surface.encode("utf-8")).hexdigest()


class AuditLog:
    """Append-only audit log. Stores surface hashes, not raw surfaces."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self.records: list[AuditRecord] = []

    def append(self, record: AuditRecord) -> None:
        self.records.append(record)
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(record.model_dump_json() + "\n")

    def dump(self) -> list[dict]:
        return [json.loads(r.model_dump_json()) for r in self.records]
