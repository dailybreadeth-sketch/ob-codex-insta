from pathlib import Path, PurePosixPath
import json
import subprocess
import tempfile
import unittest

from system.scripts.vault_ops.checkpoint_scope import (
    StagedChange,
    checkpoint_excluded_projects,
    read_staged_changes,
    stage_checkpoint,
    unregistered_project_directories,
    validate_checkpoint_changes,
)


class CheckpointScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "projects" / "codex-lab").mkdir(parents=True)
        (self.root / "projects" / "antigravity-app").mkdir()
        (self.root / "projects" / "OWNERS.json").write_text(
            json.dumps({
                "version": 1,
                "projects": {
                    "codex-lab": {"owner": "codex", "other_runtime_policy": "no-touch"},
                    "antigravity-app": {"owner": "antigravity", "other_runtime_policy": "no-touch"},
                },
            }),
            encoding="utf-8",
        )

    def test_codex_excludes_every_antigravity_owner(self) -> None:
        self.assertEqual(
            checkpoint_excluded_projects(self.root, "codex"),
            ("antigravity-app",),
        )

    def test_new_antigravity_owner_is_excluded_without_code_change(self) -> None:
        data = json.loads((self.root / "projects" / "OWNERS.json").read_text())
        data["projects"]["future-app"] = {
            "owner": "antigravity",
            "other_runtime_policy": "no-touch",
        }
        (self.root / "projects" / "OWNERS.json").write_text(json.dumps(data))
        self.assertEqual(
            checkpoint_excluded_projects(self.root, "codex"),
            ("antigravity-app", "future-app"),
        )

    def test_existing_unregistered_project_blocks_staging(self) -> None:
        (self.root / "projects" / "unknown-app").mkdir()
        self.assertEqual(
            unregistered_project_directories(self.root),
            ("unknown-app",),
        )

    def test_foreign_owned_staged_path_is_rejected(self) -> None:
        changes = (StagedChange("M", (PurePosixPath("projects/antigravity-app/main.py"),)),)
        errors = validate_checkpoint_changes(self.root, "codex", changes)
        self.assertIn("project is antigravity-owned: antigravity-app", errors)

    def test_absent_unregistered_legacy_deletion_is_allowed(self) -> None:
        changes = (StagedChange("D", (PurePosixPath("projects/retired/README.md"),)),)
        self.assertEqual(validate_checkpoint_changes(self.root, "codex", changes), ())

    def test_absent_unregistered_rename_source_is_allowed(self) -> None:
        changes = (StagedChange("R", (
            PurePosixPath("projects/retired/README.md"),
            PurePosixPath("docs/retained.md"),
        )),)
        self.assertEqual(validate_checkpoint_changes(self.root, "codex", changes), ())

    def test_antigravity_rejects_shared_root_change(self) -> None:
        changes = (StagedChange("M", (PurePosixPath("README.md"),)),)
        errors = validate_checkpoint_changes(self.root, "antigravity", changes)
        self.assertIn("shared root governance is codex-owned: README.md", errors)


class CheckpointStageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.root, check=True)
        (self.root / "projects" / "codex-lab").mkdir(parents=True)
        (self.root / "projects" / "antigravity-app").mkdir()
        (self.root / "projects" / "OWNERS.json").write_text(json.dumps({
            "version": 1,
            "projects": {
                "codex-lab": {"owner": "codex", "other_runtime_policy": "no-touch"},
                "antigravity-app": {"owner": "antigravity", "other_runtime_policy": "no-touch"},
            },
        }))

    def test_codex_stage_automatically_excludes_antigravity_project(self) -> None:
        (self.root / "README.md").write_text("root")
        (self.root / "projects" / "codex-lab" / "a.md").write_text("codex")
        (self.root / "projects" / "antigravity-app" / "a.md").write_text("ag")
        changes = stage_checkpoint(self.root, "codex")
        paths = {path.as_posix() for change in changes for path in change.paths}
        self.assertIn("README.md", paths)
        self.assertIn("projects/codex-lab/a.md", paths)
        self.assertNotIn("projects/antigravity-app/a.md", paths)

    def test_read_staged_changes_preserves_rename_paths(self) -> None:
        (self.root / "old.md").write_text("same")
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "base"], cwd=self.root, check=True)
        (self.root / "old.md").rename(self.root / "new.md")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        change = next(item for item in read_staged_changes(self.root) if item.status == "R")
        self.assertEqual(change.paths, (PurePosixPath("old.md"), PurePosixPath("new.md")))
