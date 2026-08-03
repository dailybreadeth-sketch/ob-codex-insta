from datetime import date
from pathlib import Path
import shutil
import tempfile
import unittest

from system.scripts.vault_ops.project import create_project, validate_project_id
from system.scripts.vault_ops.ownership import load_owners

REPO = Path(__file__).resolve().parents[2]


class ProjectTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp())
        shutil.copytree(REPO / "system" / "templates", root / "system" / "templates")
        (root / "projects").mkdir()
        return root

    def test_creates_complete_project_capsule(self) -> None:
        root = self.make_vault()
        project = create_project(root, "alpha-project", "Alpha Project", date(2026, 7, 31))
        self.assertEqual(project, root / "projects" / "alpha-project")
        self.assertTrue((project / "PROJECT.md").is_file())
        self.assertTrue((project / "AGENTS.md").is_file())
        self.assertTrue((project / ".codex" / "config.toml").is_file())
        self.assertTrue((project / ".agents" / "skills").is_dir())
        self.assertTrue((project / ".index").is_dir())
        self.assertIn("id: alpha-project", (project / "PROJECT.md").read_text(encoding="utf-8"))
        self.assertEqual(load_owners(root)["alpha-project"].owner, "codex")

    def test_rejects_invalid_or_existing_project_ids(self) -> None:
        root = self.make_vault()
        for value in ("Alpha", "../alpha", "alpha_1", "-alpha", "alpha-"):
            with self.assertRaises(ValueError):
                validate_project_id(value)
        create_project(root, "alpha", "Alpha", date(2026, 7, 31))
        with self.assertRaises(FileExistsError):
            create_project(root, "alpha", "Alpha", date(2026, 7, 31))


if __name__ == "__main__":
    unittest.main()
