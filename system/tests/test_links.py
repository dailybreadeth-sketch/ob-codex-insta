from pathlib import Path
from contextlib import redirect_stdout
import io
import json
import tempfile
import unittest

from system.scripts.vault_ops.cli import dispatch
from system.scripts.vault_ops.links import check_markdown_links


class MarkdownLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())

    def write(self, relative: str, text: str = "") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_owners(self, project_id: str, owner: str) -> None:
        self.write(
            "projects/OWNERS.json",
            json.dumps(
                {
                    "version": 1,
                    "projects": {
                        project_id: {
                            "owner": owner,
                            "other_runtime_policy": "no-touch",
                        }
                    },
                }
            ),
        )

    def test_reports_missing_relative_markdown_target(self) -> None:
        source = self.write("wiki/INDEX.md", "[missing](notes/missing.md)\n")

        broken = check_markdown_links(self.root, [source.parent])

        self.assertEqual(len(broken), 1)
        self.assertEqual(broken[0].source, Path("wiki/INDEX.md"))
        self.assertEqual(broken[0].target, "notes/missing.md")

    def test_accepts_existing_target_with_fragment_and_url_encoding(self) -> None:
        self.write("wiki/notes/a file.md", "# A\n")
        self.write("wiki/INDEX.md", "[a](notes/a%20file.md#section)\n")

        broken = check_markdown_links(self.root, [self.root / "wiki"])

        self.assertEqual(broken, [])

    def test_ignores_remote_anchor_data_and_absolute_targets(self) -> None:
        self.write(
            "wiki/INDEX.md",
            "[web](https://example.com) [mail](mailto:a@example.com) "
            "[anchor](#here) ![data](data:image/png;base64,abc) [abs](/tmp/a.md)\n",
        )

        broken = check_markdown_links(self.root, [self.root])

        self.assertEqual(broken, [])

    def test_skips_registered_antigravity_project(self) -> None:
        self.write_owners("naver_screen_agent", "antigravity")
        self.write("projects/naver_screen_agent/README.md", "[missing](none.md)\n")

        broken = check_markdown_links(self.root, [self.root])

        self.assertEqual(broken, [])

    def test_skips_fenced_examples_and_workspace_scratch(self) -> None:
        self.write("README.md", "```md\n[example](missing.md)\n```\n")
        self.write(".worktrees/old/README.md", "[missing](none.md)\n")
        self.write(".superpowers/run/report.md", "[missing](none.md)\n")

        broken = check_markdown_links(self.root, [self.root])

        self.assertEqual(broken, [])

    def test_cli_returns_one_for_broken_links(self) -> None:
        self.write("README.md", "[missing](missing.md)\n")

        with redirect_stdout(io.StringIO()):
            result = dispatch(self.root, ["links"])

        self.assertEqual(result, 1)


if __name__ == "__main__":
    unittest.main()
