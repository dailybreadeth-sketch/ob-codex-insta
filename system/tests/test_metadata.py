from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.metadata import (
    parse_document,
    parse_frontmatter,
    parse_project_manifest,
)


class MetadataTests(unittest.TestCase):
    def write(self, name: str, text: str) -> Path:
        root = Path(tempfile.mkdtemp())
        path = root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_parses_note_frontmatter_and_heading(self) -> None:
        path = self.write(
            "note.md",
            "---\n"
            "type: note\n"
            "status: draft\n"
            "tags: [customer, onboarding]\n"
            "sources:\n"
            "  - \"[[interview-001]]\"\n"
            "updated: 2026-07-31\n"
            "---\n"
            "# 고객은 설정을 어려워한다\n\n근거 본문\n",
        )
        document = parse_document(path)
        self.assertEqual(document.title, "고객은 설정을 어려워한다")
        self.assertEqual(document.tags, ("customer", "onboarding"))
        self.assertEqual(document.sources, ("[[interview-001]]",))

    def test_rejects_unknown_nested_frontmatter(self) -> None:
        text = "---\ntype: note\nowner:\n  name: person\n---\n# 제목\n"
        with self.assertRaisesRegex(ValueError, "nested mappings"):
            parse_frontmatter(text)

    def test_parses_project_manifest(self) -> None:
        path = self.write(
            "PROJECT.md",
            "---\n"
            "id: alpha-project\n"
            "status: active\n"
            "type: software\n"
            "updated: 2026-07-31\n"
            "default_search_scope: project\n"
            "active_skills:\n"
            "  - vault-search\n"
            "validation:\n"
            "  - python3 -m unittest\n"
            "---\n# Alpha\n",
        )
        manifest = parse_project_manifest(path)
        self.assertEqual(manifest.project_id, "alpha-project")
        self.assertEqual(manifest.active_skills, ("vault-search",))
        self.assertEqual(manifest.validation, ("python3 -m unittest",))


if __name__ == "__main__":
    unittest.main()
