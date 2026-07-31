from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[2]


class GuidanceTests(unittest.TestCase):
    def test_root_agents_routes_context_ladder(self) -> None:
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 200)
        self.assertIn("PROJECT.md", text); self.assertIn("SSOT", text); self.assertIn("전체 볼트", text)

    def test_common_skills_have_metadata(self) -> None:
        for name in {"project-new", "project-enter", "vault-search", "note-promote", "vault-doctor"}:
            text = (REPO / ".agents/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: ")); self.assertIn("description:", text)
