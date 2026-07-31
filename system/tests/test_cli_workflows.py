from pathlib import Path
import subprocess
import tempfile
import unittest

from system.scripts.vault_ops.cli import dispatch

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

    def test_promote_requires_draft_note_with_sources(self) -> None:
        root = Path(tempfile.mkdtemp())
        note = root / "projects" / "alpha" / "notes" / "claim.md"
        note.parent.mkdir(parents=True)
        note.write_text(
            "---\n"
            "type: note\n"
            "status: verified\n"
            "tags: []\n"
            "sources: []\n"
            "updated: 2026-07-31\n"
            "---\n"
            "# Claim\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "draft note"):
            dispatch(
                root,
                [
                    "promote",
                    "--project",
                    "alpha",
                    "--source",
                    "notes/claim.md",
                    "--target",
                    "ssot/claim.md",
                    "--approval",
                    "user",
                ],
            )

    def test_promote_writes_approved_ssot_and_audit(self) -> None:
        root = Path(tempfile.mkdtemp())
        note = root / "projects" / "alpha" / "notes" / "claim.md"
        note.parent.mkdir(parents=True)
        note.write_text(
            "---\n"
            "type: note\n"
            "status: draft\n"
            "tags: [customer]\n"
            "sources: [\"[[interview-001]]\"]\n"
            "updated: 2026-07-31\n"
            "---\n"
            "# Claim\n\n"
            "Supported claim.\n",
            encoding="utf-8",
        )
        result = dispatch(
            root,
            [
                "promote",
                "--project",
                "alpha",
                "--source",
                "notes/claim.md",
                "--target",
                "ssot/claim.md",
                "--approval",
                "user",
            ],
        )
        self.assertEqual(result, 0)
        target_text = (root / "projects" / "alpha" / "ssot" / "claim.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("type: ssot", target_text)
        self.assertIn("status: approved", target_text)
        self.assertIn("last_verified:", target_text)
        self.assertIn("[[interview-001]]", target_text)
        audit_files = list((root / "projects" / "alpha" / "audit").glob("*.jsonl"))
        self.assertEqual(len(audit_files), 1)
