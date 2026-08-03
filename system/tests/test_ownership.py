import json
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.ownership import (
    load_owners,
    owner_for_target,
    register_owner,
)


class OwnershipTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / "projects").mkdir()
        return root

    def test_loads_antigravity_no_touch_owner(self) -> None:
        root = self.make_vault()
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

        owners = load_owners(root)

        self.assertEqual(owners["naver_screen_agent"].owner, "antigravity")
        self.assertEqual(
            owners["naver_screen_agent"].other_runtime_policy,
            "no-touch",
        )

    def test_registers_owner_and_resolves_nested_target(self) -> None:
        root = self.make_vault()

        register_owner(root, "research", "codex")
        ownership = owner_for_target(
            root,
            root / "projects" / "research" / "notes" / "claim.md",
        )

        self.assertIsNotNone(ownership)
        self.assertEqual(ownership.owner, "codex")

    def test_rejects_unknown_owner_and_duplicate_registration(self) -> None:
        root = self.make_vault()

        with self.assertRaisesRegex(ValueError, "owner must be codex or antigravity"):
            register_owner(root, "alpha", "gemini")
        register_owner(root, "alpha", "codex")
        with self.assertRaisesRegex(ValueError, "already registered"):
            register_owner(root, "alpha", "antigravity")

    def test_rejects_malformed_registry_policy(self) -> None:
        root = self.make_vault()
        (root / "projects" / "OWNERS.json").write_text(
            '{"version":1,"projects":{"alpha":{"owner":"codex"}}}',
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "other_runtime_policy"):
            load_owners(root)


if __name__ == "__main__":
    unittest.main()
