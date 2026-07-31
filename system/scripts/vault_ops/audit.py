"""Small redacted append-only audit events."""

from dataclasses import asdict, dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import re
from typing import Mapping

SECRET = re.compile(r"sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|(?i:(?:token|secret|password|api_key)\s*=\s*\S+)")


@dataclass(frozen=True)
class AuditEvent:
    time: str; project: str; action: str; summary: str; result: str
    target: str | None = None; sources: tuple[str, ...] = (); approval: str | None = None
    validation: tuple[str, ...] = (); commit: str | None = None


def audit_path_for(vault_root: Path, cwd: Path, timestamp: datetime) -> Path:
    relative = cwd.resolve().relative_to(vault_root.resolve())
    stem = timestamp.strftime("%Y-%m.jsonl")
    return vault_root / relative.parts[0] / relative.parts[1] / "audit" / stem if relative.parts[:1] == ("projects",) and len(relative.parts) > 1 else vault_root / "system" / "audit" / stem


def ensure_audit_ready(vault_root: Path, cwd: Path) -> None:
    destination = audit_path_for(vault_root, cwd, datetime.now().astimezone())
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not os.access(destination.parent, os.W_OK):
        raise OSError(f"audit directory is not writable: {destination.parent}")


def validate_event(data: Mapping[str, object]) -> list[str]:
    return [f"{key} is required" for key in ("time", "project", "action", "summary", "result") if not data.get(key)]


def append_event(vault_root: Path, cwd: Path, event: AuditEvent) -> Path:
    destination = audit_path_for(vault_root, cwd, datetime.fromisoformat(event.time))
    ensure_audit_ready(vault_root, cwd)
    data = asdict(event)
    data = {key: SECRET.sub("[REDACTED]", value) if isinstance(value, str) else value for key, value in data.items()}
    errors = validate_event(data)
    if errors: raise ValueError("; ".join(errors))
    with destination.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
        handle.flush(); os.fsync(handle.fileno())
    return destination
