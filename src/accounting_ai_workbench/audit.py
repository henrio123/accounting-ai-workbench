"""JSONL audit log that hashes raw input and never writes the raw text."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def hash_input(text: str) -> str:
    """Return a SHA-256 hex digest of the UTF-8 encoded input text."""

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def append_audit(
    log_path: Path | str,
    *,
    input_sha256: str,
    decision: str,
    finding_count: int,
    rule_ids: list[str],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Append one JSONL line. The raw invoice text is intentionally not stored."""

    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    record: dict[str, Any] = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "input_sha256": input_sha256,
        "decision": decision,
        "finding_count": finding_count,
        "rule_ids": rule_ids,
    }
    if extra:
        for k, v in extra.items():
            if k in record:
                continue
            record[k] = v
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record
