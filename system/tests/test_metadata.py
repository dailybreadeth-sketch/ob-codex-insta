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

    def test_parses_complete_atomic_note_metadata(self) -> None:
        path = self.write(
            "claim--customer-need.md",
            "---\n"
            "id: claim--customer-need\n"
            "type: claim\n"
            "status: verified\n"
            "scope: project:alpha\n"
            "title: Customer need\n"
            "tags: [customer]\n"
            "sources: [\"[[interview-001]]\"]\n"
            "related: [\"[[concept--onboarding]]\"]\n"
            "confidence: high\n"
            "created: 2026-07-31\n"
            "updated: 2026-07-31\n"
            "---\n"
            "# Customer need\n",
        )
        document = parse_document(path)
        self.assertEqual(document.id, "claim--customer-need")
        self.assertEqual(document.scope, "project:alpha")
        self.assertEqual(document.related, ("[[concept--onboarding]]",))
        self.assertEqual(document.confidence, "high")
        self.assertEqual(document.created, "2026-07-31")

    def test_rejects_atomic_note_without_source(self) -> None:
        path = self.write(
            "claim--customer-need.md",
            "---\nid: claim--customer-need\ntype: claim\nstatus: draft\nscope: global\ntitle: Customer need\n"
            "tags: []\nsources: []\nrelated: []\nconfidence: low\ncreated: 2026-07-31\nupdated: 2026-07-31\n"
            "---\n# Customer need\n",
        )
        with self.assertRaisesRegex(ValueError, "requires at least one source"):
            parse_document(path)

    def test_rejects_atomic_note_with_unknown_status(self) -> None:
        path = self.write(
            "claim--customer-need.md",
            "---\nid: claim--customer-need\ntype: claim\nstatus: pending\nscope: global\ntitle: Customer need\n"
            "tags: []\nsources: [\"[[interview-001]]\"]\nrelated: []\nconfidence: low\ncreated: 2026-07-31\nupdated: 2026-07-31\n"
            "---\n# Customer need\n",
        )
        with self.assertRaisesRegex(ValueError, "atomic status"):
            parse_document(path)

    def test_rejects_atomic_note_with_invalid_scope(self) -> None:
        path = self.write(
            "claim--customer-need.md",
            "---\nid: claim--customer-need\ntype: claim\nstatus: draft\nscope: project:Alpha\ntitle: Customer need\n"
            "tags: []\nsources: [\"[[interview-001]]\"]\nrelated: []\nconfidence: low\ncreated: 2026-07-31\nupdated: 2026-07-31\n"
            "---\n# Customer need\n",
        )
        with self.assertRaisesRegex(ValueError, "scope"):
            parse_document(path)

    def test_rejects_atomic_note_without_related_key(self) -> None:
        path = self.write(
            "claim--customer-need.md",
            "---\nid: claim--customer-need\ntype: claim\nstatus: draft\nscope: global\ntitle: Customer need\n"
            "tags: []\nsources: [\"[[interview-001]]\"]\nconfidence: low\ncreated: 2026-07-31\nupdated: 2026-07-31\n"
            "---\n# Customer need\n",
        )
        with self.assertRaisesRegex(ValueError, "missing related"):
            parse_document(path)

    def test_atomic_template_states_korean_title_and_body_default(self) -> None:
        template = Path(__file__).parents[2] / "system/templates/note.md"
        data, body = parse_frontmatter(template.read_text(encoding="utf-8"))
        self.assertEqual(data["title"], "__KOREAN_TITLE__")
        self.assertIn("# __KOREAN_TITLE__", body)
        self.assertIn("제목과 본문은 한국어를 기본값으로 작성합니다.", body)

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
