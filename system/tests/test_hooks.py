from pathlib import Path
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from system.scripts import hook
from system.scripts.vault_ops.hook_policy import command_is_read_only, command_is_write


class HookTests(unittest.TestCase):
    def test_checkpoint_commands_have_expected_write_policy(self) -> None:
        check = "python3 system/scripts/vault.py checkpoint-check --runtime codex"
        stage = "python3 system/scripts/vault.py checkpoint-stage --runtime codex"
        self.assertTrue(command_is_read_only(check))
        self.assertTrue(command_is_write(stage))

    def test_denies_codex_patch_to_antigravity_project(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / "projects" / "naver_screen_agent").mkdir(parents=True)
        (root / "projects" / "OWNERS.json").write_text(
            json.dumps(
                {
                    "version": 1,
                    "projects": {
                        "naver_screen_agent": {
                            "owner": "antigravity",
                            "other_runtime_policy": "no-touch",
                        }
                    },
                }
            ),
            encoding="utf-8",
        )
        payload = {
            "cwd": str(root),
            "tool_name": "apply_patch",
            "tool_input": {
                "command": (
                    "*** Begin Patch\n"
                    "*** Update File: projects/naver_screen_agent/main.py\n"
                    "*** End Patch"
                )
            },
        }

        response = hook.pre_tool_use(payload)

        self.assertEqual(
            response["hookSpecificOutput"]["permissionDecision"],
            "deny",
        )
        self.assertIn("antigravity", response["hookSpecificOutput"]["permissionDecisionReason"])

    def test_blocks_direct_ssot_patch(self) -> None:
        response = hook.pre_tool_use({"cwd": "/vault/projects/alpha", "tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Update File: ssot/a.md\n*** End Patch"}})
        self.assertEqual(response["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_allows_note_patch_when_audit_is_ready(self) -> None:
        payload = {"cwd": "/vault/projects/alpha", "tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Add File: notes/a.md\n*** End Patch"}}
        with patch.object(hook, "find_vault_root", return_value=Path("/vault")), patch.object(hook, "ensure_audit_ready", return_value=None):
            self.assertEqual(hook.pre_tool_use(payload), {})

    def test_blocks_write_when_audit_is_unavailable(self) -> None:
        payload = {"cwd": "/vault/projects/alpha", "tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Add File: notes/a.md\n*** End Patch"}}
        with patch.object(hook, "find_vault_root", return_value=Path("/vault")), patch.object(hook, "ensure_audit_ready", side_effect=OSError("unavailable")):
            self.assertEqual(hook.pre_tool_use(payload)["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_blocks_bash_write_to_protected_ssot(self) -> None:
        payload = {
            "cwd": "/vault/projects/alpha",
            "tool_name": "Bash",
            "tool_input": {"command": "cp notes/a.md ssot/a.md"},
        }
        response = hook.pre_tool_use(payload)
        self.assertEqual(
            response["hookSpecificOutput"]["permissionDecision"],
            "deny",
        )

    def test_blocks_python_write_to_protected_ssot_without_shell_marker(self) -> None:
        payload = {
            "cwd": "/vault/projects/alpha",
            "tool_name": "Bash",
            "tool_input": {
                "command": "python3 -c \"open('ssot/a.md','w').write('changed')\""
            },
        }

        response = hook.pre_tool_use(payload)

        self.assertEqual(
            response["hookSpecificOutput"]["permissionDecision"],
            "deny",
        )

    def test_post_uses_paths_not_patch_body(self) -> None:
        root = Path(tempfile.mkdtemp()); (root / "projects/alpha").mkdir(parents=True)
        payload = {"cwd": str(root / "projects/alpha"), "tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Update File: notes/a.md\n+secret\n*** End Patch"}, "tool_response": {"result": "ok"}}
        with patch.object(hook, "find_vault_root", return_value=root): event = hook.post_tool_use(payload)
        self.assertEqual(event.target, "notes/a.md"); self.assertNotIn("secret", event.summary)

    def test_post_ignores_read_only_bash(self) -> None:
        payload = {
            "cwd": "/vault/projects/alpha",
            "tool_name": "Bash",
            "tool_input": {"command": "rg pricing notes"},
            "tool_response": {"result": "ok"},
        }
        self.assertIsNone(hook.post_tool_use(payload))

    def test_hook_script_reads_stdin_and_returns_pre_decision(self) -> None:
        root = Path(tempfile.mkdtemp())
        project = root / "projects" / "alpha"
        project.mkdir(parents=True)
        payload = {
            "cwd": str(project),
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: ssot/a.md\n*** End Patch"
            },
        }
        result = subprocess.run(
            ["python3", str(Path(hook.__file__)), "pre"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        response = json.loads(result.stdout)
        self.assertEqual(
            response["hookSpecificOutput"]["permissionDecision"],
            "deny",
        )

    def test_post_hook_script_appends_project_audit_event(self) -> None:
        root = Path(tempfile.mkdtemp())
        project = root / "projects" / "alpha"
        project.mkdir(parents=True)
        payload = {
            "cwd": str(project),
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: notes/a.md\n*** End Patch"
            },
            "tool_response": {"result": "ok"},
        }
        result = subprocess.run(
            ["python3", str(Path(hook.__file__)), "post"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        audit_files = list((project / "audit").glob("**/*.jsonl"))
        self.assertEqual(len(audit_files), 1)
        self.assertIn('"target":"notes/a.md"', audit_files[0].read_text(encoding="utf-8"))
