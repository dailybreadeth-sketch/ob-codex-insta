from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.cli import dispatch


class CliWorkflowTests(unittest.TestCase):
    def test_search_returns_project_ssot(self) -> None:
        root = Path(tempfile.mkdtemp())
        ssot = root / "projects" / "alpha" / "ssot" / "v1-scope.md"
        ssot.parent.mkdir(parents=True)
        ssot.write_text(
            "---\n"
            "type: ssot\n"
            "status: approved\n"
            "sources: [\"[[design-spec]]\"]\n"
            "---\n"
            "# V1 scope\n",
            encoding="utf-8",
        )
        stdout = StringIO()
        with redirect_stdout(stdout):
            result = dispatch(
                root,
                ["search", "--project", "alpha", "--scope", "project", "--query", "V1"],
            )
        self.assertEqual(result, 0)
        self.assertIn("projects/alpha/ssot/v1-scope.md", stdout.getvalue())

    def test_promote_command_is_not_registered(self) -> None:
        with self.assertRaises(SystemExit):
            dispatch(
                Path(tempfile.mkdtemp()),
                [
                    "promote",
                    "--project",
                    "alpha",
                    "--source",
                    "notes/claim.md",
                    "--target",
                    "ssot/claim.md",
                ],
            )

    def test_checkpoint_check_reports_count(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / "projects").mkdir()
        (root / "projects" / "OWNERS.json").write_text('{"version":1,"projects":{}}')
        import subprocess
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        stdout = StringIO()
        with redirect_stdout(stdout):
            result = dispatch(root, ["checkpoint-check", "--runtime", "codex"])
        self.assertEqual(result, 0)
        self.assertEqual(stdout.getvalue(), "checked\t0\n")
