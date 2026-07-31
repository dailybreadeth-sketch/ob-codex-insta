from pathlib import Path
import subprocess
import unittest

REPO = Path(__file__).resolve().parents[2]


class CliWorkflowTests(unittest.TestCase):
    def run_vault(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["python3", "system/scripts/vault.py", *args], cwd=REPO, text=True, capture_output=True)

    def test_search_returns_pilot_ssot(self) -> None:
        result = self.run_vault("search", "--project", "osdn-system", "--scope", "project", "--query", "V1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("projects/osdn-system/ssot/v1-scope.md", result.stdout)

    def test_promote_requires_approval(self) -> None:
        result = self.run_vault("promote", "--project", "osdn-system", "--source", "notes/context-ladder.md", "--target", "ssot/context.md")
        self.assertEqual(result.returncode, 2)
