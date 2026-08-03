from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.audit import AuditEvent, append_event, audit_path_for, ensure_audit_ready, validate_event


class AuditTests(unittest.TestCase):
    def test_routes_project_event_to_monthly_jsonl(self) -> None:
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha" / "work"
        cwd.mkdir(parents=True)
        self.assertEqual(
            audit_path_for(
                root,
                cwd,
                datetime(2026, 7, 31, tzinfo=timezone.utc),
                "codex",
                "thread-a",
            ).relative_to(root).as_posix(),
            "projects/alpha/audit/codex/2026-07-thread-a.jsonl",
        )

    def test_runtime_audits_have_distinct_paths(self) -> None:
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha"
        cwd.mkdir(parents=True)
        timestamp = datetime(2026, 7, 31, tzinfo=timezone.utc)

        codex = audit_path_for(root, cwd, timestamp, "codex", "thread-a")
        antigravity = audit_path_for(root, cwd, timestamp, "antigravity", "run-b")

        self.assertNotEqual(codex, antigravity)
        self.assertIn("/codex/", codex.as_posix())
        self.assertIn("/antigravity/", antigravity.as_posix())

    def test_appends_redacted_event(self) -> None:
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha"
        cwd.mkdir(parents=True)
        path = append_event(root, cwd, AuditEvent("2026-07-31T16:20:00+09:00", "alpha", "file.write", "saved sk-abcdefghijklmnopqrstuvwxyz123456", "success", target="notes/a.md"))
        row = json.loads(path.read_text(encoding="utf-8"))
        self.assertNotIn("sk-abcdefghijklmnopqrstuvwxyz123456", json.dumps(row))
        self.assertEqual(row["target"], "notes/a.md")

    def test_rejects_missing_fields_and_creates_audit_directory(self) -> None:
        self.assertIn("time is required", validate_event({"project": "alpha"}))
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha" / "notes"
        cwd.mkdir(parents=True)
        ensure_audit_ready(root, cwd)
        self.assertTrue((root / "projects" / "alpha" / "audit").is_dir())
