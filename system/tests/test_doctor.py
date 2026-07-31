from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.doctor import run_doctor


class DoctorTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp()); (root / ".codex").mkdir()
        (root / ".codex" / "config.toml").write_text('sandbox_mode = "workspace-write"\n', encoding="utf-8")
        project = root / "projects" / "alpha"; (project / ".codex").mkdir(parents=True)
        (project / ".codex" / "config.toml").write_text('model_reasoning_effort = "medium"\n', encoding="utf-8")
        (project / "AGENTS.md").write_text("# Alpha\n", encoding="utf-8")
        (project / "PROJECT.md").write_text('---\nid: alpha\nstatus: active\ntype: software\nupdated: 2026-07-31\ndefault_search_scope: project\nactive_skills: []\nvalidation: []\n---\n# Alpha\n', encoding="utf-8")
        for name in ("inbox", "ssot", "notes", "sources", "work", "outputs", "audit", ".index"): (project / name).mkdir()
        return root
    def test_quick_doctor_passes_complete_capsule(self) -> None:
        self.assertFalse([item for item in run_doctor(self.make_vault(), "alpha", quick=True) if item.status == "fail"])

    def test_quick_doctor_allows_missing_disposable_index(self) -> None:
        root = self.make_vault()
        (root / "projects" / "alpha" / ".index").rmdir()
        self.assertFalse([item for item in run_doctor(root, "alpha", quick=True) if item.status == "fail"])

    def test_doctor_rejects_forbidden_project_sandbox(self) -> None:
        root = self.make_vault(); (root / "projects/alpha/.codex/config.toml").write_text('sandbox_mode = "danger-full-access"\n')
        self.assertTrue(any(item.check == "config" and item.status == "fail" for item in run_doctor(root, "alpha")))
