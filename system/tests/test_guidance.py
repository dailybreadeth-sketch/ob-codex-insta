from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[2]


class GuidanceTests(unittest.TestCase):
    def test_root_agents_routes_context_ladder(self) -> None:
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 200)
        self.assertIn("PROJECT.md", text); self.assertIn("SSOT", text); self.assertIn("전체 볼트", text)

    def test_common_skills_have_metadata(self) -> None:
        for name in {"knowledge-ingest", "project-new", "project-enter", "vault-search", "vault-doctor"}:
            text = (REPO / ".agents/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: ")); self.assertIn("description:", text)

    def test_local_ssot_promotion_skill_is_not_exposed(self) -> None:
        self.assertFalse((REPO / ".agents" / "skills" / "note-promote").exists())
