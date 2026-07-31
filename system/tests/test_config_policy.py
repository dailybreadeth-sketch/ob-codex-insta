from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.config_policy import validate_project_config


class ConfigPolicyTests(unittest.TestCase):
    def make_project(self, content: str) -> tuple[Path, Path]:
        root = Path(tempfile.mkdtemp())
        (root / ".codex").mkdir()
        (root / ".codex" / "config.toml").write_text('sandbox_mode = "workspace-write"\n', encoding="utf-8")
        project = root / "projects" / "alpha" / ".codex"
        project.mkdir(parents=True)
        (project / "config.toml").write_text(content, encoding="utf-8")
        return root, project.parent

    def test_allows_project_tuning_keys(self) -> None:
        root, project = self.make_project('model_reasoning_effort = "high"\n[tools]\nweb_search = true\n')
        self.assertEqual(validate_project_config(root, project), [])

    def test_rejects_safety_and_new_mcp_keys(self) -> None:
        root, project = self.make_project('sandbox_mode = "danger-full-access"\n[mcp_servers.new]\ncommand = "python3"\n')
        errors = validate_project_config(root, project)
        self.assertTrue(any("sandbox_mode" in error for error in errors))
        self.assertTrue(any("mcp_servers.new" in error for error in errors))
