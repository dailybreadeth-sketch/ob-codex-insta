from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.indexer import build_catalog
from system.scripts.vault_ops.search import search_documents


class SearchTests(unittest.TestCase):
    def write(self, root: Path, relative: str, text: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_project_scope_excludes_wiki_and_other_projects(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.write(root, "projects/alpha/ssot/pricing.md", '---\ntype: ssot\nstatus: approved\nlast_verified: 2026-07-31\nsources: ["[[source-a]]"]\n---\n# 가격 기준\n알파 가격은 10입니다.\n')
        self.write(root, "wiki/concepts/pricing.md", '---\ntype: note\nstatus: verified\ntags: [pricing]\nsources: []\nupdated: 2026-07-31\n---\n# 가격 개념\n공통 가격입니다.\n')
        self.write(root, "projects/beta/notes/pricing.md", '---\ntype: note\nstatus: draft\ntags: [pricing]\nsources: []\nupdated: 2026-07-31\n---\n# 베타 가격\n베타 가격입니다.\n')
        build_catalog([root / "projects" / "alpha", root / "wiki", root / "projects" / "beta"], root / "projects" / "alpha" / ".index" / "codex" / "catalog.jsonl")
        hits = search_documents(root, "alpha", "가격", scope="project")
        self.assertEqual([hit.path.as_posix() for hit in hits], ["projects/alpha/ssot/pricing.md"])

    def test_global_scope_ranks_approved_project_ssot_first(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.write(root, "projects/alpha/ssot/pricing.md", '---\ntype: ssot\nstatus: approved\nlast_verified: 2026-07-31\nsources: ["[[source-a]]"]\n---\n# 가격 기준\n알파 가격은 10입니다.\n')
        self.write(root, "wiki/concepts/pricing.md", '---\ntype: note\nstatus: verified\ntags: [pricing]\nsources: []\nupdated: 2026-07-31\n---\n# 가격 개념\n공통 가격입니다.\n')
        hits = search_documents(root, "alpha", "가격", scope="global")
        self.assertEqual(hits[0].path.as_posix(), "projects/alpha/ssot/pricing.md")
