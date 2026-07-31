from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.naming import (
    resolve_note_target,
    validate_atomic_filename,
)


class NamingTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / "projects" / "alpha").mkdir(parents=True)
        return root

    def test_accepts_atomic_kebab_filename(self) -> None:
        validate_atomic_filename("claim--project-ssot-precedence.md")

    def test_rejects_invalid_atomic_filenames(self) -> None:
        for name in ("Claim--x.md", "claim_project.md", "note.md", "claim--한글.md"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_atomic_filename(name)

    def test_resolves_global_and_project_targets(self) -> None:
        root = self.make_vault()
        self.assertEqual(
            resolve_note_target(root, "global", "concept--atomic-note.md"),
            root / "wiki/notes/concept--atomic-note.md",
        )
        self.assertEqual(
            resolve_note_target(root, "project:alpha", "claim--customer-need.md"),
            root / "projects/alpha/notes/claim--customer-need.md",
        )

    def test_rejects_project_scope_for_missing_project(self) -> None:
        root = self.make_vault()
        with self.assertRaisesRegex(ValueError, "project scope"):
            resolve_note_target(root, "project:does-not-exist", "claim--customer-need.md")


if __name__ == "__main__":
    unittest.main()
