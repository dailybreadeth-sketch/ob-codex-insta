from pathlib import Path
import json
import tempfile
import unittest

from system.scripts import antigravity_hook
from system.scripts.vault_ops.hook_policy import is_protected_path
from system.scripts.vault_ops.checkpoint import acquire_checkpoint, release_checkpoint
from system.scripts.vault_ops.checkpoint_scope import checkpoint_excluded_projects
from system.scripts.vault_ops.ownership import load_owners


class AntigravityHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / ".git").mkdir()
        self.project = self.root / "projects" / "alpha"
        for name in ("audit", "notes", "ssot"):
            (self.project / name).mkdir(parents=True, exist_ok=True)
        (self.root / "projects" / "codex-project").mkdir()
        (self.root / "projects" / "OWNERS.json").write_text(
            json.dumps(
                {
                    "version": 1,
                    "projects": {
                        "alpha": {
                            "owner": "antigravity",
                            "other_runtime_policy": "no-touch",
                        },
                        "codex-project": {
                            "owner": "codex",
                            "other_runtime_policy": "no-touch",
                        },
                    },
                }
            ),
            encoding="utf-8",
        )
        self.artifacts = self.root / "artifacts"

    def payload(
        self,
        name: str,
        args: dict[str, object],
        step: int = 1,
    ) -> dict[str, object]:
        return {
            "toolCall": {"name": name, "args": args},
            "stepIdx": step,
            "conversationId": "conversation-1",
            "workspacePaths": [str(self.root)],
            "artifactDirectoryPath": str(self.artifacts),
        }

    def post_payload(self, step: int = 1, error: str = "") -> dict[str, object]:
        return {
            "stepIdx": step,
            "error": error,
            "conversationId": "conversation-1",
            "workspacePaths": [str(self.root)],
            "artifactDirectoryPath": str(self.artifacts),
        }

    def test_protects_governance_and_secret_paths(self) -> None:
        for path in (
            "projects/alpha/ssot/core.md",
            "system/scripts/tool.py",
            ".codex/config.toml",
            ".git/config",
            "projects/alpha/AGENTS.md",
            "projects/alpha/PROJECT.md",
            ".env",
        ):
            with self.subTest(path=path):
                self.assertTrue(is_protected_path(path))
        self.assertFalse(is_protected_path("projects/alpha/notes/claim.md"))

    def test_denies_direct_file_write_to_ssot(self) -> None:
        payload = self.payload(
            "write_to_file",
            {
                "TargetFile": str(self.project / "ssot" / "core.md"),
                "CodeContent": "secret body",
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")
        self.assertIn("protected", response["reason"])

    def test_denies_file_write_through_symlink_into_ssot(self) -> None:
        protected = self.project / "ssot" / "core.md"
        protected.write_text("approved", encoding="utf-8")
        alias = self.project / "notes" / "alias.md"
        alias.symlink_to(protected)
        payload = self.payload(
            "replace_file_content",
            {"TargetFile": str(alias), "ReplacementContent": "changed"},
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")

    def test_note_write_requires_review_and_records_redacted_success(self) -> None:
        target = self.project / "notes" / "claim.md"
        payload = self.payload(
            "write_to_file",
            {"TargetFile": str(target), "CodeContent": "private source body"},
        )

        response = antigravity_hook.pre_tool_use(payload)
        post_response = antigravity_hook.post_tool_use(self.post_payload())

        self.assertEqual(response["decision"], "ask")
        self.assertEqual(post_response, {})
        audit_files = list((self.project / "audit").glob("**/*.jsonl"))
        self.assertEqual(len(audit_files), 1)
        event = json.loads(audit_files[0].read_text(encoding="utf-8"))
        self.assertEqual(event["action"], "file.write")
        self.assertEqual(event["result"], "success")
        self.assertEqual(event["target"], "projects/alpha/notes/claim.md")
        self.assertNotIn("private source body", audit_files[0].read_text(encoding="utf-8"))

    def test_denies_write_to_codex_owned_project(self) -> None:
        target = self.root / "projects" / "codex-project" / "notes" / "claim.md"
        payload = self.payload(
            "write_to_file",
            {"TargetFile": str(target), "CodeContent": "changed"},
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")
        self.assertIn("codex", response["reason"])
        self.assertEqual(load_owners(self.root)["codex-project"].owner, "codex")

    def test_first_file_write_auto_registers_antigravity_project(self) -> None:
        target = self.root / "projects" / "future-app" / "notes" / "idea.md"
        payload = self.payload(
            "write_to_file",
            {"TargetFile": str(target), "CodeContent": "draft"},
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "ask")
        self.assertEqual(load_owners(self.root)["future-app"].owner, "antigravity")
        self.assertIn(
            "future-app",
            checkpoint_excluded_projects(self.root, "codex"),
        )

    def test_first_root_command_auto_registers_referenced_project(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": "mkdir projects/future-app",
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "ask")
        self.assertEqual(load_owners(self.root)["future-app"].owner, "antigravity")

    def test_denies_direct_file_write_outside_owned_projects(self) -> None:
        payload = self.payload(
            "write_to_file",
            {
                "TargetFile": str(self.root / "README-draft.md"),
                "CodeContent": "changed",
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")
        self.assertIn("owned project", response["reason"])

    def test_denies_root_command_without_owned_project_target(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": "touch README-draft.md",
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")
        self.assertIn("owned project", response["reason"])

    def test_allows_root_command_targeting_owned_project(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": "touch projects/alpha/notes/claim.md",
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "ask")

    def test_git_checkpoint_is_serialized_between_runtimes(self) -> None:
        self.assertIsNone(acquire_checkpoint(self.root, "codex", "thread-a"))

        response = antigravity_hook.pre_tool_use(
            self.payload(
                "run_command",
                {"CommandLine": "git add main.py", "Cwd": str(self.project)},
            )
        )

        self.assertEqual(response["decision"], "deny")
        self.assertIn("codex", response["reason"])
        release_checkpoint(self.root, "codex", "thread-a")

    def test_project_registration_is_codex_owned(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": (
                    "python3 system/scripts/vault.py register future-project "
                    "--owner antigravity"
                ),
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")
        self.assertIn("codex-owned", response["reason"])

    def test_protected_shell_write_is_denied(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": "printf changed > projects/alpha/ssot/core.md",
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")

    def test_relative_write_from_protected_working_directory_is_denied(self) -> None:
        protected_cwd = self.root / "system" / "scripts"
        protected_cwd.mkdir(parents=True)
        payload = self.payload(
            "run_command",
            {"CommandLine": "touch pwn.py", "Cwd": str(protected_cwd)},
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")

    def test_python_write_without_shell_marker_is_denied(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": (
                    "python3 -c \"open('projects/alpha/ssot/core.md','w')"
                    ".write('changed')\""
                ),
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")

    def test_find_delete_against_protected_path_is_denied(self) -> None:
        payload = self.payload(
            "run_command",
            {"CommandLine": "find system -delete", "Cwd": str(self.root)},
        )

        response = antigravity_hook.pre_tool_use(payload)

        self.assertEqual(response["decision"], "deny")

    def test_read_only_command_is_not_audited(self) -> None:
        payload = self.payload(
            "run_command",
            {
                "CommandLine": "python3 -m unittest discover -s system/tests -v",
                "Cwd": str(self.root),
            },
        )

        response = antigravity_hook.pre_tool_use(payload)
        antigravity_hook.post_tool_use(self.post_payload())

        self.assertEqual(response["decision"], "ask")
        self.assertEqual(list((self.project / "audit").glob("*.jsonl")), [])
        self.assertFalse((self.root / "system" / "audit").exists())
        self.assertFalse(self.artifacts.exists())

    def test_failed_write_records_failure_without_error_body(self) -> None:
        target = self.project / "notes" / "claim.md"
        payload = self.payload(
            "replace_file_content",
            {
                "TargetFile": str(target),
                "ReplacementContent": "sensitive replacement",
            },
            step=7,
        )

        antigravity_hook.pre_tool_use(payload)
        antigravity_hook.post_tool_use(
            self.post_payload(step=7, error="tool leaked sensitive replacement")
        )

        audit_file = next((self.project / "audit").glob("**/*.jsonl"))
        event = json.loads(audit_file.read_text(encoding="utf-8"))
        self.assertEqual(event["result"], "failure")
        self.assertNotIn("sensitive replacement", audit_file.read_text(encoding="utf-8"))

    def test_malformed_pre_tool_payload_is_denied(self) -> None:
        response = antigravity_hook.pre_tool_use(
            {
                "stepIdx": 1,
                "conversationId": "conversation-1",
                "workspacePaths": [str(self.root)],
                "artifactDirectoryPath": str(self.artifacts),
            }
        )

        self.assertEqual(response["decision"], "deny")


if __name__ == "__main__":
    unittest.main()
