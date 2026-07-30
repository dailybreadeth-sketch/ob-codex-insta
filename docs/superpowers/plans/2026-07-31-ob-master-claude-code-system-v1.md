# ob_master Claude Code System V1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Markdown-first Claude Code operating system in `ob_master` with project-isolated context, approval-gated SSOT changes, lightweight search, append-only audit events, and one-command validation.

**Architecture:** A small shell launcher starts Claude inside one project while explicitly applying the vault-level settings file. Python standard-library modules provide deterministic project creation, metadata parsing, indexing, search, audit logging, and diagnostics; Claude Skills provide the human-facing workflows. Markdown remains canonical, while generated `.index/` files are disposable.

**Tech Stack:** POSIX shell, Python 3 standard library, `unittest`, Markdown/YAML-frontmatter subset, JSONL, Git, Claude Code project settings and Skills.

## Global Constraints

- The vault is the only source of durable knowledge; Claude Code auto memory must be disabled.
- Markdown files are canonical; `.index/` content must be deletable and reproducible.
- Default retrieval is project-only. Wiki and other projects require explicit scope expansion.
- SSOT writes require an explicit user approval prompt before the write.
- Knowledge, settings, and project-structure writes must append at least one valid audit event; the audit logger’s own append is excluded to prevent recursion.
- Full transcripts, document bodies, long command output, passwords, tokens, and API keys must never be copied into audit events.
- Runtime code may use only the Python 3 standard library; no database, package install, or background server.
- Root and project `CLAUDE.md` files must each remain below 200 lines.
- Remote Git configuration and `git push` automation are out of scope.
- All commands in this plan run from `/Users/hejjoon/Workspace/ob_master`.

---

## File Map

| File or directory | Responsibility |
|---|---|
| `bin/ob` | Validate a project ID, set `OB_MASTER_ROOT`, enter the project, and start Claude with root settings. |
| `CLAUDE.md` | Small always-loaded vault constitution and Context Ladder. |
| `.claude/settings.json` | Root safety, auto-memory, permission, and Hook configuration passed by `bin/ob`. |
| `.claude/skills/*/SKILL.md` | On-demand user workflows for project creation, search, SSOT promotion, and diagnostics. |
| `system/policies/*.md` | Human-readable detailed policies referenced by Skills and `CLAUDE.md`. |
| `system/templates/note.md` | Canonical atomic-note template. |
| `system/templates/ssot.md` | Canonical approved-SSOT template. |
| `system/templates/project/` | Files copied into each newly created project. |
| `system/scripts/vault.py` | Stable CLI entrypoint for all deterministic vault operations. |
| `system/scripts/vault_ops/metadata.py` | Parse the controlled YAML-frontmatter subset and Markdown titles. |
| `system/scripts/vault_ops/project.py` | Validate IDs and create projects from the template. |
| `system/scripts/vault_ops/indexer.py` | Build reproducible JSONL catalogs from Markdown. |
| `system/scripts/vault_ops/search.py` | Apply project-first scoped ranking and return cited hits. |
| `system/scripts/vault_ops/audit.py` | Route, validate, redact, and append audit events. |
| `system/scripts/vault_ops/doctor.py` | Run structure, metadata, link, settings, audit, and index diagnostics. |
| `system/scripts/hooks/guard_hook.py` | Fail closed when audit is unavailable; force approval for SSOT, destructive, and external actions. |
| `system/scripts/hooks/audit_hook.py` | Convert Claude Hook inputs into minimal redacted JSONL events. |
| `system/tests/` | Standard-library unit, integration, policy, and end-to-end tests. |
| `wiki/INDEX.md` | Small human and Claude map of shared knowledge. |
| `projects/ob-master-system/` | First real pilot project built from the approved system design. |

## Stable Interfaces

The implementation must preserve these signatures across tasks:

```python
# system/scripts/vault_ops/metadata.py
@dataclass(frozen=True)
class Document:
    path: Path
    title: str
    doc_type: str
    status: str
    tags: tuple[str, ...]
    sources: tuple[str, ...]
    updated: str | None
    last_verified: str | None
    body: str

def parse_document(path: Path) -> Document: ...
def iter_markdown(roots: Sequence[Path]) -> Iterator[Path]: ...

# system/scripts/vault_ops/project.py
def validate_project_id(project_id: str) -> None: ...
def create_project(
    vault_root: Path,
    project_id: str,
    title: str,
    created_date: date | None = None,
) -> Path: ...

# system/scripts/vault_ops/indexer.py
def build_catalog(roots: Sequence[Path], output_path: Path) -> list[dict[str, object]]: ...
def load_catalog(path: Path) -> list[dict[str, object]]: ...

# system/scripts/vault_ops/search.py
@dataclass(frozen=True)
class SearchHit:
    path: Path
    title: str
    doc_type: str
    status: str
    score: int
    excerpt: str

def search_documents(
    vault_root: Path,
    project_id: str,
    query: str,
    scope: str = "project",
    limit: int = 5,
) -> list[SearchHit]: ...

# system/scripts/vault_ops/audit.py
@dataclass(frozen=True)
class AuditEvent:
    time: str
    project: str
    action: str
    summary: str
    result: str
    target: str | None = None
    sources: tuple[str, ...] = ()
    approval: str | None = None

def audit_path_for(vault_root: Path, cwd: Path, timestamp: datetime) -> Path: ...
def append_event(vault_root: Path, cwd: Path, event: AuditEvent) -> Path: ...
def validate_event(data: Mapping[str, object]) -> list[str]: ...

# system/scripts/vault_ops/doctor.py
@dataclass(frozen=True)
class Diagnostic:
    check: str
    status: str
    path: str
    message: str

def run_doctor(vault_root: Path, project_id: str | None = None) -> list[Diagnostic]: ...
```

---

### Task 1: Project Launcher and Settings-Source Contract

**Files:**
- Create: `bin/ob`
- Create: `system/tests/test_launcher.py`

**Interfaces:**
- Consumes: an existing `projects/<id>/` directory and root `.claude/settings.json`.
- Produces: an interactive Claude process whose cwd is the project, whose `OB_MASTER_ROOT` is the vault root, and whose first arguments are `--settings <vault>/.claude/settings.json`.

- [ ] **Step 1: Write the failing launcher tests**

```python
# system/tests/test_launcher.py
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]


class LauncherTests(unittest.TestCase):
    def make_vault(self) -> tuple[Path, Path]:
        root = Path(tempfile.mkdtemp())
        (root / "bin").mkdir()
        shutil.copy2(REPO / "bin" / "ob", root / "bin" / "ob")
        (root / ".claude").mkdir()
        (root / ".claude" / "settings.json").write_text("{}\n", encoding="utf-8")
        (root / "projects" / "alpha").mkdir(parents=True)
        fake_bin = root / "fake-bin"
        fake_bin.mkdir()
        fake = fake_bin / "claude"
        fake.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "pathlib.Path(os.environ['OB_TEST_CAPTURE']).write_text(json.dumps({"
            "'cwd': os.getcwd(), 'argv': sys.argv[1:], "
            "'root': os.environ.get('OB_MASTER_ROOT')}))\n",
            encoding="utf-8",
        )
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        return root, fake_bin

    def test_launcher_passes_root_settings_and_project_cwd(self):
        root, fake_bin = self.make_vault()
        capture = root / "capture.json"
        env = os.environ | {
            "PATH": f"{fake_bin}:{os.environ['PATH']}",
            "OB_TEST_CAPTURE": str(capture),
        }
        result = subprocess.run(
            [str(root / "bin" / "ob"), "alpha", "--model", "sonnet"],
            env=env,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(capture.read_text(encoding="utf-8"))
        self.assertEqual(data["cwd"], str(root / "projects" / "alpha"))
        self.assertEqual(data["root"], str(root))
        self.assertEqual(
            data["argv"],
            ["--settings", str(root / ".claude" / "settings.json"), "--model", "sonnet"],
        )

    def test_launcher_rejects_traversal_and_unknown_project(self):
        root, fake_bin = self.make_vault()
        env = os.environ | {"PATH": f"{fake_bin}:{os.environ['PATH']}"}
        for project_id in ("../alpha", "Alpha", "missing"):
            result = subprocess.run(
                [str(root / "bin" / "ob"), project_id],
                env=env,
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the test and verify the missing launcher fails**

Run:

```bash
python3 -m unittest system.tests.test_launcher -v
```

Expected: FAIL because `bin/ob` does not exist.

- [ ] **Step 3: Implement the minimal safe launcher**

```sh
#!/bin/sh
set -eu

OB_MASTER_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
export OB_MASTER_ROOT

if [ "$#" -lt 1 ]; then
  echo "사용법: ./bin/ob <project-id> [claude-options]" >&2
  exit 2
fi

project_id=$1
shift

case "$project_id" in
  ""|*[!a-z0-9-]*|-*|*-)
    echo "프로젝트 ID는 소문자, 숫자, 하이픈만 사용할 수 있습니다: $project_id" >&2
    exit 2
    ;;
esac

project_dir="$OB_MASTER_ROOT/projects/$project_id"
settings_file="$OB_MASTER_ROOT/.claude/settings.json"

if [ ! -d "$project_dir" ]; then
  echo "프로젝트를 찾을 수 없습니다: $project_id" >&2
  exit 2
fi

if [ ! -f "$settings_file" ]; then
  echo "공통 Claude 설정을 찾을 수 없습니다: $settings_file" >&2
  exit 2
fi

cd "$project_dir"
exec claude --settings "$settings_file" "$@"
```

Make it executable:

```bash
chmod +x bin/ob
```

- [ ] **Step 4: Run the launcher tests**

Run:

```bash
python3 -m unittest system.tests.test_launcher -v
```

Expected: 2 tests PASS.

- [ ] **Step 5: Commit the launcher**

```bash
git add bin/ob system/tests/test_launcher.py
git commit -m "feat: add safe project launcher"
```

---

### Task 2: Controlled Frontmatter, Templates, and Project Creation

**Files:**
- Create: `system/scripts/vault_ops/__init__.py`
- Create: `system/scripts/vault_ops/metadata.py`
- Create: `system/scripts/vault_ops/project.py`
- Create: `system/scripts/vault_ops/cli.py`
- Create: `system/scripts/vault.py`
- Create: `system/templates/note.md`
- Create: `system/templates/ssot.md`
- Create: `system/templates/project/CLAUDE.md`
- Create: `system/templates/project/INDEX.md`
- Create: `system/templates/project/.claude/settings.json`
- Create: `system/tests/test_metadata.py`
- Create: `system/tests/test_project.py`
- Modify: `.gitignore`

**Interfaces:**
- Consumes: the exact signatures in “Stable Interfaces.”
- Produces: `parse_document()`, `create_project()`, and CLI command `python3 system/scripts/vault.py new PROJECT_ID --title TITLE`.

- [ ] **Step 1: Write failing metadata tests**

```python
# system/tests/test_metadata.py
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.metadata import parse_document


class MetadataTests(unittest.TestCase):
    def write(self, text: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "note.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_parses_controlled_frontmatter_and_title(self):
        path = self.write(
            "---\n"
            "type: note\n"
            "status: draft\n"
            "tags: [customer, interview]\n"
            "source: \"[[interview-2026-07-31]]\"\n"
            "updated: 2026-07-31\n"
            "---\n"
            "# 고객은 설정을 어려워한다\n\n근거 본문\n"
        )
        doc = parse_document(path)
        self.assertEqual(doc.title, "고객은 설정을 어려워한다")
        self.assertEqual(doc.doc_type, "note")
        self.assertEqual(doc.tags, ("customer", "interview"))
        self.assertEqual(doc.sources, ("[[interview-2026-07-31]]",))
        self.assertEqual(doc.updated, "2026-07-31")

    def test_parses_ssot_block_sources(self):
        path = self.write(
            "---\ntype: ssot\nstatus: approved\nlast_verified: 2026-07-31\n"
            "sources:\n  - \"[[source-a]]\"\n  - \"[[source-b]]\"\n---\n# 기준\n"
        )
        doc = parse_document(path)
        self.assertEqual(doc.sources, ("[[source-a]]", "[[source-b]]"))
        self.assertEqual(doc.last_verified, "2026-07-31")

    def test_rejects_missing_frontmatter(self):
        with self.assertRaises(ValueError):
            parse_document(self.write("# 제목만 있음\n"))
```

- [ ] **Step 2: Run metadata tests and verify import failure**

Run:

```bash
python3 -m unittest system.tests.test_metadata -v
```

Expected: FAIL because `vault_ops.metadata` does not exist.

- [ ] **Step 3: Implement the controlled parser**

Implement `Document`, `parse_document()`, and `iter_markdown()` in `metadata.py`. The parser must:

```python
SCALAR_KEYS = {"type", "status", "source", "updated", "last_verified"}
LIST_KEYS = {"tags", "sources"}
EXCLUDED_DIRS = {".git", ".superpowers", ".index", "__pycache__", "audit"}
```

Algorithm:

1. Require first line `---` and a second `---` delimiter.
2. Parse only top-level `key: value`, inline lists `[a, b]`, and indented `- item` blocks.
3. Strip matching single or double quotes from scalar values.
4. Treat `source` as a one-item `sources` tuple.
5. Use the first `# ` heading as title, falling back to the filename stem.
6. Raise `ValueError(f"{path}: ...")` for malformed controlled frontmatter.
7. `iter_markdown()` must sort paths and skip `EXCLUDED_DIRS`.

- [ ] **Step 4: Run metadata tests**

Run:

```bash
python3 -m unittest system.tests.test_metadata -v
```

Expected: 3 tests PASS.

- [ ] **Step 5: Write failing project-creation tests**

```python
# system/tests/test_project.py
from datetime import date
from pathlib import Path
import shutil
import tempfile
import unittest

from system.scripts.vault_ops.project import create_project, validate_project_id

REPO = Path(__file__).resolve().parents[2]


class ProjectTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp())
        shutil.copytree(REPO / "system" / "templates", root / "system" / "templates")
        return root

    def test_creates_complete_project_contract(self):
        root = self.make_vault()
        project = create_project(root, "alpha-shop", "Alpha Shop", date(2026, 7, 31))
        expected = {
            "CLAUDE.md", "INDEX.md", "ssot", "notes", "inbox",
            ".claude", ".claude/settings.json", ".claude/skills", "audit/events", ".index",
        }
        actual = {
            str(path.relative_to(project))
            for path in project.rglob("*")
        }
        self.assertTrue(expected.issubset(actual))
        self.assertIn("alpha-shop", (project / "INDEX.md").read_text(encoding="utf-8"))
        self.assertIn("Alpha Shop", (project / "INDEX.md").read_text(encoding="utf-8"))

    def test_refuses_invalid_or_existing_project(self):
        root = self.make_vault()
        for value in ("Alpha", "../alpha", "-alpha", "alpha-"):
            with self.assertRaises(ValueError):
                validate_project_id(value)
        create_project(root, "alpha", "Alpha", date(2026, 7, 31))
        with self.assertRaises(FileExistsError):
            create_project(root, "alpha", "Alpha", date(2026, 7, 31))
```

- [ ] **Step 6: Run project tests and verify failure**

Run:

```bash
python3 -m unittest system.tests.test_project -v
```

Expected: FAIL because `vault_ops.project` does not exist.

- [ ] **Step 7: Add exact templates**

`system/templates/note.md`:

```markdown
---
type: note
status: draft
tags: []
source: ""
updated: {{DATE}}
---

# {{TITLE}}

{{BODY}}
```

`system/templates/ssot.md`:

```markdown
---
type: ssot
status: approved
last_verified: {{DATE}}
sources: []
---

# {{TITLE}}

{{BODY}}
```

`system/templates/project/INDEX.md` must contain the rendered project title, ID, creation date, links to `ssot/`, `notes/`, and a section named `사용 가능한 스킬`. `CLAUDE.md` must state project-only search as the default and point to `INDEX.md`. The project settings file must be valid JSON and contain only project-local extension points:

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "ask": [],
    "deny": []
  }
}
```

- [ ] **Step 8: Implement project creation and CLI**

`project.py` must validate with:

```python
PROJECT_ID = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
REQUIRED_DIRS = (
    "ssot", "notes", "inbox", ".claude/skills", "audit/events", ".index"
)
```

Render only `{{PROJECT_ID}}`, `{{PROJECT_TITLE}}`, and `{{CREATED_DATE}}`. Copy into a temporary sibling directory and rename it to the final path only after all files and directories are complete, so a failure cannot leave a half-created project.

`vault.py` delegates to `vault_ops.cli.main()`. Add the exact command:

```bash
python3 system/scripts/vault.py new alpha-shop --title "Alpha Shop"
```

Successful output must be:

```text
CREATED projects/alpha-shop
```

Add `__pycache__/` and `*.pyc` to `.gitignore` so running the standard-library tests never dirties the worktree.

- [ ] **Step 9: Run metadata and project tests**

Run:

```bash
python3 -m unittest system.tests.test_metadata system.tests.test_project -v
```

Expected: 5 tests PASS.

- [ ] **Step 10: Commit parser, templates, and project creation**

```bash
git add .gitignore system/scripts system/templates system/tests/test_metadata.py system/tests/test_project.py
git commit -m "feat: add atomic note and project contracts"
```

---

### Task 3: Rebuildable Index and Project-First Search

**Files:**
- Create: `system/scripts/vault_ops/indexer.py`
- Create: `system/scripts/vault_ops/search.py`
- Modify: `system/scripts/vault_ops/cli.py`
- Create: `system/tests/test_search.py`

**Interfaces:**
- Consumes: `parse_document()` and `iter_markdown()` from Task 2.
- Produces: `build_catalog()`, `load_catalog()`, `search_documents()`, CLI `index` and `search`.

- [ ] **Step 1: Write failing search isolation and ranking tests**

```python
# system/tests/test_search.py
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.indexer import build_catalog, load_catalog
from system.scripts.vault_ops.search import search_documents


def write_note(path: Path, title: str, body: str, doc_type: str = "note") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    status = "approved" if doc_type == "ssot" else "draft"
    path.write_text(
        f"---\ntype: {doc_type}\nstatus: {status}\ntags: [customer]\n"
        f"updated: 2026-07-31\n---\n# {title}\n\n{body}\n",
        encoding="utf-8",
    )


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        write_note(self.root / "projects/alpha/ssot/customer.md", "Alpha 고객", "설정이 어렵다", "ssot")
        write_note(self.root / "projects/alpha/notes/interview.md", "Alpha 인터뷰", "설정 화면 관찰")
        write_note(self.root / "projects/beta/ssot/customer.md", "Beta 고객", "배송이 느리다", "ssot")
        write_note(self.root / "wiki/concepts/onboarding.md", "온보딩 원칙", "설정은 단계적으로")

    def test_project_scope_never_leaks_other_project_or_wiki(self):
        hits = search_documents(self.root, "alpha", "설정", scope="project", limit=10)
        paths = [str(hit.path) for hit in hits]
        self.assertTrue(paths)
        self.assertTrue(all("/projects/alpha/" in path for path in paths))

    def test_wiki_scope_keeps_project_ssot_before_shared_note(self):
        hits = search_documents(self.root, "alpha", "설정", scope="wiki", limit=10)
        self.assertIn("/projects/alpha/ssot/", str(hits[0].path))
        self.assertTrue(any("/wiki/" in str(hit.path) for hit in hits))
        self.assertFalse(any("/projects/beta/" in str(hit.path) for hit in hits))

    def test_all_scope_adds_other_projects_last(self):
        hits = search_documents(self.root, "alpha", "고객", scope="all", limit=10)
        scores = {str(hit.path): hit.score for hit in hits}
        alpha = next(score for path, score in scores.items() if "/projects/alpha/" in path)
        beta = next(score for path, score in scores.items() if "/projects/beta/" in path)
        self.assertGreater(alpha, beta)

    def test_catalog_round_trip_is_rebuildable(self):
        output = self.root / "projects/alpha/.index/documents.jsonl"
        first = build_catalog([self.root / "projects/alpha"], output)
        output.unlink()
        second = build_catalog([self.root / "projects/alpha"], output)
        self.assertEqual(first, second)
        self.assertEqual(load_catalog(output), second)
```

- [ ] **Step 2: Run search tests and verify import failure**

Run:

```bash
python3 -m unittest system.tests.test_search -v
```

Expected: FAIL because index and search modules do not exist.

- [ ] **Step 3: Implement deterministic catalogs**

Each JSONL catalog record must have exactly these keys. The `updated` value is `Document.updated` for notes and `Document.last_verified` for SSOT:

```python
{
    "path": "projects/alpha/ssot/customer.md",
    "title": "Alpha 고객",
    "type": "ssot",
    "status": "approved",
    "tags": ["customer"],
    "updated": "2026-07-31",
}
```

`build_catalog()` must sort by POSIX path, write to a temporary file, `os.replace()` it into place, and return the same list it wrote. `load_catalog()` must reject malformed JSON or missing required keys with `ValueError`.

- [ ] **Step 4: Implement scoped ranking and fallback**

Use these base scores before query matches:

```python
BASE_SCORE = {
    "project_ssot": 100,
    "project_note": 60,
    "wiki": 30,
    "other_project": 10,
}
```

Add 20 for a title match, 10 for a tag match, and 1 for a body match. Split the query on whitespace, lowercase Latin text, and require at least one term match. Sort by descending score and then POSIX path.

When a relevant catalog is missing or invalid:

1. If `rg` exists, run `rg --files -g '*.md'` only within the allowed scope roots.
2. Otherwise use `iter_markdown()`.
3. Parse candidates and continue without persisting a new index during a read-only search.

Valid scopes are exactly `project`, `wiki`, and `all`; reject every other value.

- [ ] **Step 5: Add CLI commands**

Commands:

```bash
python3 system/scripts/vault.py index --project alpha
python3 system/scripts/vault.py search --project alpha --scope project --limit 5 "설정"
```

The `index --project alpha` command rebuilds both:

- `projects/alpha/.index/documents.jsonl` from that project’s `ssot/` and `notes/`.
- `wiki/.index/documents.jsonl` from `wiki/concepts/`, `wiki/entities/`, and `wiki/sources/`.

It must not index `inbox/`, `audit/`, `.superpowers/`, `.git/`, or another project.

Search output is one JSON object per line with `path`, `title`, `type`, `status`, `score`, and `excerpt`. Paths are relative to the vault root.

- [ ] **Step 6: Run search and existing tests**

Run:

```bash
python3 -m unittest system.tests.test_metadata system.tests.test_project system.tests.test_search -v
```

Expected: 9 tests PASS.

- [ ] **Step 7: Commit search**

```bash
git add system/scripts/vault_ops/indexer.py system/scripts/vault_ops/search.py system/scripts/vault_ops/cli.py system/tests/test_search.py
git commit -m "feat: add project-first Markdown search"
```

---

### Task 4: Minimal Append-Only Audit Events

**Files:**
- Create: `system/scripts/vault_ops/audit.py`
- Modify: `system/scripts/vault_ops/cli.py`
- Create: `system/tests/test_audit.py`

**Interfaces:**
- Consumes: vault root, cwd, and `AuditEvent`.
- Produces: monthly project or system JSONL with one validated, redacted event per line; CLI `audit`.

- [ ] **Step 1: Write failing audit tests**

```python
# system/tests/test_audit.py
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.audit import AuditEvent, append_event, validate_event


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "projects/alpha").mkdir(parents=True)

    def test_routes_project_event_to_monthly_jsonl(self):
        event = AuditEvent(
            time="2026-07-31T15:20:00+09:00",
            project="alpha",
            action="ssot.update",
            summary="승인된 고객 문제 반영",
            result="success",
            target="ssot/customer.md",
            sources=("notes/interview.md",),
            approval="user",
        )
        path = append_event(self.root, self.root / "projects/alpha", event)
        self.assertEqual(path, self.root / "projects/alpha/audit/events/2026-07.jsonl")
        data = json.loads(path.read_text(encoding="utf-8").strip())
        self.assertEqual(validate_event(data), [])
        self.assertNotIn("content", data)

    def test_routes_non_project_event_to_system_audit(self):
        event = AuditEvent(
            time="2026-07-31T15:20:00+09:00",
            project="system",
            action="session.start",
            summary="볼트 루트 세션 시작",
            result="success",
        )
        path = append_event(self.root, self.root, event)
        self.assertEqual(path, self.root / "system/audit/2026-07.jsonl")

    def test_rejects_missing_fields_and_secret_shaped_values(self):
        self.assertIn("time", validate_event({"action": "x"}))
        event = AuditEvent(
            time="2026-07-31T15:20:00+09:00",
            project="alpha",
            action="tool.write",
            summary="token=sk-secret-value",
            result="success",
        )
        with self.assertRaises(ValueError):
            append_event(self.root, self.root / "projects/alpha", event)
```

- [ ] **Step 2: Run audit tests and verify import failure**

Run:

```bash
python3 -m unittest system.tests.test_audit -v
```

Expected: FAIL because `vault_ops.audit` does not exist.

- [ ] **Step 3: Implement validation, redaction guard, and atomic append**

Required fields:

```python
REQUIRED_FIELDS = ("time", "project", "action", "summary", "result")
OPTIONAL_FIELDS = ("target", "sources", "approval")
SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b"),
    re.compile(r"(?i)\b(api[_-]?key|password|token)\s*[:=]\s*\S+"),
)
```

`append_event()` must:

1. Convert the dataclass with `asdict()`.
2. Omit `None`, empty tuple, and empty string optional values.
3. Validate ISO-8601 time, allowed result `success|failure|denied|pending`, field types, and secret patterns.
4. Resolve the output path from cwd without accepting a caller-provided path.
5. Create only the target audit directory.
6. Append one compact `json.dumps(..., ensure_ascii=False, separators=(",", ":")) + "\n"` using `os.open(..., O_APPEND|O_CREAT|O_WRONLY, 0o600)`.
7. Call `os.fsync()` before closing.

- [ ] **Step 4: Add CLI audit command and project-creation event**

Exact example:

```bash
python3 system/scripts/vault.py audit \
  --cwd projects/alpha \
  --action note.create \
  --summary "인터뷰 원자노트 생성" \
  --target notes/interview.md \
  --result success
```

The CLI constructs time internally in the local timezone and never accepts document content or command output. Add repeatable `--source PATH` and optional `--approval VALUE` arguments so approval workflows can record evidence without copying document bodies.

Modify the existing `new` command so that, after the atomic project rename succeeds, it appends this event to the new project:

```json
{"project":"alpha-shop","action":"project.create","summary":"프로젝트 패키지 생성","result":"success","target":"projects/alpha-shop"}
```

If this audit append fails, report the failure, leave the complete project directory in place for recovery, and exit non-zero. Never delete the new project automatically.

- [ ] **Step 5: Run audit tests**

Run:

```bash
python3 -m unittest system.tests.test_audit -v
```

Expected: 3 tests PASS.

- [ ] **Step 6: Commit audit core**

```bash
git add system/scripts/vault_ops/audit.py system/scripts/vault_ops/cli.py system/tests/test_audit.py
git commit -m "feat: add append-only audit events"
```

---

### Task 5: Claude Safety Hooks and Root Settings

**Files:**
- Create: `system/scripts/hooks/guard_hook.py`
- Create: `system/scripts/hooks/audit_hook.py`
- Create: `.claude/settings.json`
- Create: `system/tests/test_hooks.py`
- Create: `system/tests/test_settings.py`

**Interfaces:**
- Consumes: Claude Hook JSON on stdin, `OB_MASTER_ROOT`, and Task 4 audit functions.
- Produces: PreToolUse `ask` or `deny` decisions and minimal audit events for session, instruction, tool, permission, and stop events.

- [ ] **Step 1: Write failing guard tests**

```python
# system/tests/test_hooks.py
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
GUARD = REPO / "system/scripts/hooks/guard_hook.py"
AUDIT = REPO / "system/scripts/hooks/audit_hook.py"


class HookTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.project = self.root / "projects/alpha"
        (self.project / "ssot").mkdir(parents=True)
        (self.project / "audit/events").mkdir(parents=True)
        self.env = os.environ | {"OB_MASTER_ROOT": str(self.root)}

    def run_hook(self, script: Path, payload: dict) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["python3", str(script)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            env=self.env,
        )

    def test_ssot_edit_always_asks(self):
        result = self.run_hook(GUARD, {
            "hook_event_name": "PreToolUse",
            "cwd": str(self.project),
            "tool_name": "Edit",
            "tool_input": {"file_path": str(self.project / "ssot/customer.md")},
        })
        decision = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "ask")
        self.assertIn("SSOT", decision["permissionDecisionReason"])

    def test_missing_audit_directory_denies_write(self):
        (self.project / "audit/events").rmdir()
        result = self.run_hook(GUARD, {
            "hook_event_name": "PreToolUse",
            "cwd": str(self.project),
            "tool_name": "Write",
            "tool_input": {"file_path": str(self.project / "notes/a.md"), "content": "secret body"},
        })
        decision = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "deny")

    def test_destructive_or_external_bash_asks_and_reset_hard_denies(self):
        for command in ("rm notes/a.md", "git push origin main", "curl https://example.com"):
            result = self.run_hook(GUARD, {
                "hook_event_name": "PreToolUse", "cwd": str(self.project),
                "tool_name": "Bash", "tool_input": {"command": command},
            })
            self.assertEqual(
                json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"],
                "ask",
            )
        result = self.run_hook(GUARD, {
            "hook_event_name": "PreToolUse", "cwd": str(self.project),
            "tool_name": "Bash", "tool_input": {"command": "git reset --hard"},
        })
        self.assertEqual(
            json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"],
            "deny",
        )
```

- [ ] **Step 2: Add failing audit-hook privacy test**

Append to `HookTests`:

```python
    def test_audit_hook_never_copies_write_content(self):
        result = self.run_hook(AUDIT, {
            "hook_event_name": "PostToolUse",
            "session_id": "session-1",
            "cwd": str(self.project),
            "tool_name": "Write",
            "tool_input": {
                "file_path": str(self.project / "notes/a.md"),
                "content": "PRIVATE DOCUMENT BODY",
            },
            "tool_response": {"success": True},
        })
        self.assertEqual(result.returncode, 0, result.stderr)
        log = self.project / "audit/events"
        payload = next(log.glob("*.jsonl")).read_text(encoding="utf-8")
        self.assertNotIn("PRIVATE DOCUMENT BODY", payload)
        self.assertIn("notes/a.md", payload)
```

- [ ] **Step 3: Run Hook tests and verify missing files fail**

Run:

```bash
python3 -m unittest system.tests.test_hooks -v
```

Expected: FAIL because Hook scripts do not exist.

- [ ] **Step 4: Implement `guard_hook.py`**

The script must insert `system/scripts` into `sys.path`, load stdin JSON, resolve all paths, and ensure they remain under `OB_MASTER_ROOT`.

Decision helper:

```python
def decision(value: str, reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": value,
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=False))
```

Rules in order:

1. Missing or invalid `OB_MASTER_ROOT`: deny.
2. `Write`, `Edit`, or `Bash` while the current project audit directory is absent or not writable: deny.
3. `Write` or `Edit` outside the vault: deny.
4. `Write` or `Edit` under any `/ssot/`: ask with an SSOT approval reason.
5. Bash containing `git reset --hard`, `rm -rf`, or `--dangerously-skip-permissions`: deny.
6. Bash containing a standalone `rm`, `git push`, `curl`, `wget`, or `scp`: ask.
7. Otherwise exit 0 with no stdout so normal Claude permissions continue.

- [ ] **Step 5: Implement `audit_hook.py`**

Map Hook events without including raw tool content:

| Hook event | action | summary |
|---|---|---|
| `SessionStart` | `session.start` | `Claude 세션 시작` |
| `InstructionsLoaded` | `instruction.load` | `Claude 지침 로딩` |
| `PostToolUse` | `tool.<lowercase-name>` | `<tool_name> 작업 성공` |
| `PostToolUseFailure` | `tool.<lowercase-name>` | `<tool_name> 작업 실패` |
| `PermissionDenied` | `permission.denied` | `<tool_name> 권한 거부` |
| `Stop` | `session.stop` | `Claude 세션 종료` |

For `Write` and `Edit`, retain only a vault-relative `file_path` as `target`. For `InstructionsLoaded`, retain only the vault-relative `file_path`. For Bash, record no command. Skip an event when its target is inside `/audit/` to prevent recursion.

If append fails, exit 2 with a short stderr message and no sensitive data.

- [ ] **Step 6: Create root Claude settings**

`.claude/settings.json`:

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "autoMemoryEnabled": false,
  "disableBypassPermissionsMode": "disable",
  "permissions": {
    "defaultMode": "default",
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Edit(./.env)",
      "Edit(./.env.*)",
      "Edit(./secrets/**)"
    ]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit|Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/guard_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/audit_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "InstructionsLoaded": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/audit_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit|Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/audit_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUseFailure": [
      {
        "matcher": "Write|Edit|Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/audit_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "PermissionDenied": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/audit_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$OB_MASTER_ROOT/system/scripts/hooks/audit_hook.py\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

- [ ] **Step 7: Write and run settings policy tests**

```python
# system/tests/test_settings.py
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class SettingsTests(unittest.TestCase):
    def test_root_settings_enforce_ssot_contract(self):
        settings = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertFalse(settings["autoMemoryEnabled"])
        self.assertEqual(settings["disableBypassPermissionsMode"], "disable")
        self.assertEqual(settings["permissions"]["defaultMode"], "default")
        self.assertIn("PreToolUse", settings["hooks"])
        self.assertIn("PostToolUse", settings["hooks"])
        text = json.dumps(settings)
        self.assertIn("guard_hook.py", text)
        self.assertIn("audit_hook.py", text)
```

Run:

```bash
python3 -m unittest system.tests.test_hooks system.tests.test_settings -v
```

Expected: all Hook and settings tests PASS.

- [ ] **Step 8: Run the full suite**

Run:

```bash
python3 -m unittest discover -s system/tests -v
```

Expected: all tests PASS.

- [ ] **Step 9: Commit Hooks and settings**

```bash
git add .claude/settings.json system/scripts/hooks system/tests/test_hooks.py system/tests/test_settings.py
git commit -m "feat: enforce SSOT approval and audit hooks"
```

---

### Task 6: Vault Doctor

**Files:**
- Create: `system/scripts/vault_ops/doctor.py`
- Modify: `system/scripts/vault_ops/cli.py`
- Create: `system/tests/test_doctor.py`

**Interfaces:**
- Consumes: metadata, catalog, audit, root settings, and a project ID.
- Produces: `Diagnostic` records, non-zero CLI exit on any failure, and optional explicit index rebuild.

- [ ] **Step 1: Write failing diagnostics tests**

```python
# system/tests/test_doctor.py
import json
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.doctor import run_doctor


class DoctorTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / ".claude").mkdir()
        (root / ".claude/settings.json").write_text(json.dumps({
            "autoMemoryEnabled": False,
            "disableBypassPermissionsMode": "disable",
            "hooks": {
                "PreToolUse": [{"hooks": [{"command": "guard_hook.py"}]}],
                "PostToolUse": [{"hooks": [{"command": "audit_hook.py"}]}],
            },
        }), encoding="utf-8")
        project = root / "projects/alpha"
        for part in ("ssot", "notes", "inbox", ".claude/skills", "audit/events", ".index"):
            (project / part).mkdir(parents=True, exist_ok=True)
        (root / "CLAUDE.md").write_text("# Rules\n", encoding="utf-8")
        (project / "CLAUDE.md").write_text("# Project\n", encoding="utf-8")
        (project / "INDEX.md").write_text("# Alpha\n", encoding="utf-8")
        return root

    def test_clean_minimal_vault_has_no_failures(self):
        diagnostics = run_doctor(self.make_vault(), "alpha")
        self.assertFalse([d for d in diagnostics if d.status == "FAIL"])

    def test_finds_missing_metadata_broken_link_and_bad_jsonl(self):
        root = self.make_vault()
        project = root / "projects/alpha"
        (project / "notes/bad.md").write_text("# no metadata\n[[missing-note]]\n", encoding="utf-8")
        (project / "audit/events/2026-07.jsonl").write_text("{bad json}\n", encoding="utf-8")
        diagnostics = run_doctor(root, "alpha")
        messages = "\n".join(d.message for d in diagnostics if d.status == "FAIL")
        self.assertIn("frontmatter", messages)
        self.assertIn("missing-note", messages)
        self.assertIn("JSONL", messages)

    def test_finds_unsafe_settings(self):
        root = self.make_vault()
        settings_path = root / ".claude/settings.json"
        settings = json.loads(settings_path.read_text(encoding="utf-8"))
        settings["autoMemoryEnabled"] = True
        settings_path.write_text(json.dumps(settings), encoding="utf-8")
        diagnostics = run_doctor(root, "alpha")
        self.assertTrue(any(d.check == "policy" and d.status == "FAIL" for d in diagnostics))
```

- [ ] **Step 2: Run doctor tests and verify import failure**

Run:

```bash
python3 -m unittest system.tests.test_doctor -v
```

Expected: FAIL because `vault_ops.doctor` does not exist.

- [ ] **Step 3: Implement six deterministic checks**

`run_doctor()` returns one or more diagnostics for each check:

1. `structure`: root settings and CLAUDE, project CLAUDE, INDEX, and required directories.
2. `metadata`: every Markdown file under project `ssot/` and `notes/`; SSOT requires `approved`, `last_verified`, and at least one source.
3. `links`: collect Markdown stems across the whole vault while excluding `.git`, `.superpowers`, `.index`, `audit`, and `__pycache__`; then flag unresolved `[[target]]` after removing aliases and heading fragments. This permits project notes to cite approved documents under `docs/` without expanding RAG search scope.
4. `policy`: `autoMemoryEnabled is False`, bypass disabled, PreToolUse and PostToolUse present, guard and audit scripts referenced.
5. `audit`: every non-empty JSONL line parses and `validate_event()` returns no errors.
6. `index`: if catalog exists, rebuild into a temporary path and compare records; a missing catalog is `WARN`, not `FAIL`.

Statuses are exactly `PASS`, `WARN`, and `FAIL`.

- [ ] **Step 4: Add CLI output and exit behavior**

Commands:

```bash
python3 system/scripts/vault.py doctor --project alpha
python3 system/scripts/vault.py doctor --project alpha --format json
```

Text output:

```text
PASS structure projects/alpha required structure exists
PASS policy .claude/settings.json safe Claude settings active
WARN index projects/alpha/.index/documents.jsonl index is missing; run index
```

Exit 0 when there are no `FAIL` diagnostics; exit 1 otherwise.

- [ ] **Step 5: Run doctor and full tests**

Run:

```bash
python3 -m unittest system.tests.test_doctor -v
python3 -m unittest discover -s system/tests -v
```

Expected: all tests PASS.

- [ ] **Step 6: Commit Vault Doctor**

```bash
git add system/scripts/vault_ops/doctor.py system/scripts/vault_ops/cli.py system/tests/test_doctor.py
git commit -m "feat: add one-command vault diagnostics"
```

---

### Task 7: Visible Policies, Claude Constitution, and On-Demand Skills

**Files:**
- Create: `CLAUDE.md`
- Create: `system/README.md`
- Create: `system/policies/ssot.md`
- Create: `system/policies/context.md`
- Create: `system/policies/audit.md`
- Create: `system/policies/security.md`
- Create: `wiki/INDEX.md`
- Create: `wiki/concepts/INDEX.md`
- Create: `wiki/entities/INDEX.md`
- Create: `wiki/sources/INDEX.md`
- Create: `.claude/skills/project-new/SKILL.md`
- Create: `.claude/skills/vault-search/SKILL.md`
- Create: `.claude/skills/note-promote/SKILL.md`
- Create: `.claude/skills/vault-doctor/SKILL.md`
- Create: `system/tests/test_policy_docs.py`
- Modify: `system/scripts/vault_ops/doctor.py`
- Modify: `system/tests/test_doctor.py`

**Interfaces:**
- Consumes: launcher and CLI commands from Tasks 1–6.
- Produces: short always-on rules plus explicit, on-demand workflows that call deterministic tools.

- [ ] **Step 1: Write failing policy-document tests**

```python
# system/tests/test_policy_docs.py
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class PolicyDocumentTests(unittest.TestCase):
    def test_always_loaded_files_are_small(self):
        root_lines = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
        template_lines = (
            ROOT / "system/templates/project/CLAUDE.md"
        ).read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(root_lines), 200)
        self.assertLessEqual(len(template_lines), 200)

    def test_required_skills_have_frontmatter_and_are_complete(self):
        for name in ("project-new", "vault-search", "note-promote", "vault-doctor"):
            text = (
                ROOT / ".claude/skills" / name / "SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            self.assertRegex(text, r"(?m)^name: " + re.escape(name) + r"$")
            self.assertRegex(text, r"(?m)^description: .+")
            forbidden = r"\b(" + "|".join(("T" + "BD", "T" + "ODO", "FIX" + "ME")) + r")\b"
            self.assertNotRegex(text, forbidden)

    def test_note_promote_has_explicit_approval_gate(self):
        text = (
            ROOT / ".claude/skills/note-promote/SKILL.md"
        ).read_text(encoding="utf-8")
        required = (
            "변경 전", "변경 후", "근거", "명시적 승인",
            "승인 전에는 SSOT를 수정하지 않는다", "audit",
        )
        for phrase in required:
            self.assertIn(phrase, text)

    def test_visible_wiki_indexes_exist(self):
        for part in ("INDEX.md", "concepts/INDEX.md", "entities/INDEX.md", "sources/INDEX.md"):
            self.assertTrue((ROOT / "wiki" / part).is_file(), part)
```

- [ ] **Step 2: Run policy tests and verify missing files fail**

Run:

```bash
python3 -m unittest system.tests.test_policy_docs -v
```

Expected: FAIL because policies and Skills do not exist.

- [ ] **Step 3: Write the root constitution**

`CLAUDE.md` must contain only:

1. Vault purpose and the four principles.
2. Current project isolation.
3. Context Ladder in six numbered lines.
4. “Markdown canonical; `.index` derived.”
5. SSOT explicit-approval rule.
6. Audit privacy rule.
7. Secrets prohibition.
8. Links to `system/policies/*.md`.
9. Exact operator commands:

```text
프로젝트 시작: ./bin/ob ob-master-system
검색: /vault-search
SSOT 승격: /note-promote
상태 검사: /vault-doctor
```

Do not import detailed policies with `@` because imports consume startup context.

- [ ] **Step 4: Write visible policy documents**

Each document has one responsibility:

- `ssot.md`: draft → comparison → explicit approval → write → audit; conflicts stop.
- `context.md`: project, Wiki, all scopes and stop rule.
- `audit.md`: event fields, privacy exclusions, append-only behavior.
- `security.md`: secret paths, destructive/external approval, no bypass, no remote push.
- `system/README.md`: beginner sequence “start project → search → work → promote → doctor → Git checkpoint.”
- `wiki/INDEX.md`: explains concepts, entities, and sources and links their three child indexes.
- `wiki/concepts/INDEX.md`: explains that this folder contains reusable conceptual atomic notes.
- `wiki/entities/INDEX.md`: explains that this folder contains reusable person, company, and product atomic notes.
- `wiki/sources/INDEX.md`: explains that this folder contains reusable source and evidence notes.

Extend the doctor `structure` check and its clean fixture in `test_doctor.py` so these four Wiki index files are required. This keeps the stricter structural rule in the same task that creates the files.

- [ ] **Step 5: Write the four Skills**

Frontmatter:

```yaml
---
name: project-new
description: Create a new isolated project package from the vault template when the user asks to add a project.
disable-model-invocation: true
---
```

`project-new` must validate a user-supplied lowercase ID and title, then run the command with shell-quoted literal values from the confirmed user response. For example:

```bash
python3 "$OB_MASTER_ROOT/system/scripts/vault.py" new alpha-shop --title "Alpha Shop"
```

Then run doctor for the created ID and show the corresponding literal launcher command, such as `./bin/ob alpha-shop`. Do not rely on unresolved shell variables for user input.

`vault-search` allows model invocation and must:

1. Default to `--scope project`.
2. Use `wiki` only when the user explicitly asks for shared knowledge.
3. Use `all` only when the user explicitly asks for other projects.
4. Run the CLI search and cite returned paths.
5. Stop after enough evidence; never bulk-read a folder.
6. Append a `search.complete` audit event with each cited path passed through repeatable `--source`; never copy excerpts into the audit summary.

`note-promote` is user-only and must:

1. Read the draft note and target SSOT.
2. Stop with a clear explanation when the draft has no non-empty `source` or `sources`.
3. Show a four-column comparison: field, before, after, evidence.
4. Ask for explicit approval.
5. State exactly: `승인 전에는 SSOT를 수정하지 않는다.`
6. After approval, edit the SSOT, set `approved` and `last_verified`, preserve sources, append an `ssot.update` event with `--approval user` and each source path, run doctor, and show the Git diff.
7. On rejection or ambiguity, leave SSOT unchanged and append `ssot.update` with result `denied`.

`vault-doctor` is user-only and runs:

```bash
python3 "$OB_MASTER_ROOT/system/scripts/vault.py" doctor --project "$(basename "$PWD")"
```

It explains each FAIL in beginner-friendly Korean and does not modify files.

- [ ] **Step 6: Run policy and full tests**

Run:

```bash
python3 -m unittest system.tests.test_policy_docs -v
python3 -m unittest discover -s system/tests -v
```

Expected: all tests PASS.

- [ ] **Step 7: Commit policies and Skills**

```bash
git add CLAUDE.md system/README.md system/policies wiki .claude/skills system/scripts/vault_ops/doctor.py system/tests/test_doctor.py system/tests/test_policy_docs.py
git commit -m "feat: add visible vault policies and skills"
```

---

### Task 8: Real Pilot Project and End-to-End Acceptance

**Files:**
- Create: `projects/ob-master-system/` through the CLI.
- Create: `projects/ob-master-system/notes/*.md` for ten approved design decisions.
- Create: `projects/ob-master-system/ssot/system-principles.md`
- Create: `projects/ob-master-system/ssot/v1-scope.md`
- Create: `system/tests/test_e2e.py`
- Modify: `projects/ob-master-system/INDEX.md`

**Interfaces:**
- Consumes: all prior tasks.
- Produces: a real self-hosting project, valid indexes, passing doctor output, and an auditable acceptance run.

- [ ] **Step 1: Write the failing end-to-end test**

```python
# system/tests/test_e2e.py
from datetime import date
from pathlib import Path
import shutil
import tempfile
import unittest

from system.scripts.vault_ops.doctor import run_doctor
from system.scripts.vault_ops.indexer import build_catalog
from system.scripts.vault_ops.project import create_project
from system.scripts.vault_ops.search import search_documents

REPO = Path(__file__).resolve().parents[2]


class EndToEndTests(unittest.TestCase):
    def test_create_index_search_and_doctor(self):
        root = Path(tempfile.mkdtemp())
        shutil.copytree(REPO / "system", root / "system")
        shutil.copytree(REPO / ".claude", root / ".claude")
        shutil.copytree(REPO / "docs", root / "docs")
        shutil.copytree(REPO / "wiki", root / "wiki")
        shutil.copy2(REPO / "CLAUDE.md", root / "CLAUDE.md")
        project = create_project(root, "pilot", "Pilot", date(2026, 7, 31))
        note = project / "notes/markdown-canonical.md"
        note.write_text(
            "---\ntype: note\nstatus: verified\ntags: [ssot]\n"
            "source: \"[[2026-07-31-ob-master-claude-code-system-design]]\"\n"
            "updated: 2026-07-31\n---\n# Markdown이 원본이다\n\n인덱스는 파생물이다.\n",
            encoding="utf-8",
        )
        build_catalog([project / "ssot", project / "notes"], project / ".index/documents.jsonl")
        hits = search_documents(root, "pilot", "Markdown 원본", scope="project")
        self.assertEqual(hits[0].path, note)
        failures = [d for d in run_doctor(root, "pilot") if d.status == "FAIL"]
        self.assertEqual(failures, [])
```

- [ ] **Step 2: Run the end-to-end test and verify the first meaningful failure**

Run:

```bash
python3 -m unittest system.tests.test_e2e -v
```

Expected: FAIL until the integrated templates, settings, link resolution, and doctor rules work together.

- [ ] **Step 3: Create the real pilot project**

Run:

```bash
python3 system/scripts/vault.py new ob-master-system --title "ob_master Claude Code System"
```

Expected:

```text
CREATED projects/ob-master-system
```

- [ ] **Step 4: Add ten exact project atomic notes**

Create one verified atomic note for each approved decision:

1. `easy-light-fast-visible.md`
2. `project-context-is-default.md`
3. `ssot-requires-approval.md`
4. `markdown-is-canonical.md`
5. `indexes-are-derived.md`
6. `project-knowledge-vs-wiki.md`
7. `audit-events-not-transcripts.md`
8. `auto-memory-disabled.md`
9. `root-settings-require-launcher.md`
10. `secrets-stay-outside-vault.md`

Every note uses:

```yaml
type: note
status: verified
source: "[[2026-07-31-ob-master-claude-code-system-design]]"
updated: 2026-07-31
```

The body contains one approved claim from the design document, not a copy of a whole section.

- [ ] **Step 5: Add two exact SSOT documents**

`system-principles.md` summarizes the four principles and links the relevant atomic notes in `sources`.

`v1-scope.md` contains the approved V1 included and excluded scopes and links the relevant atomic notes in `sources`.

Both use `type: ssot`, `status: approved`, and `last_verified: 2026-07-31`.

- [ ] **Step 6: Update the pilot INDEX**

The project `INDEX.md` must link:

- Both SSOT documents.
- All ten atomic notes under a `결정 근거` heading.
- Four common Skills with one-line descriptions.
- The approved design and implementation plan.

- [ ] **Step 7: Build indexes and run doctor**

Run:

```bash
python3 system/scripts/vault.py index --project ob-master-system
python3 system/scripts/vault.py doctor --project ob-master-system
```

Expected: every diagnostic is PASS, with no FAIL and no missing-index WARN.

- [ ] **Step 8: Verify project, Wiki, and all scopes**

Run:

```bash
python3 system/scripts/vault.py search --project ob-master-system --scope project "자동 메모리"
python3 system/scripts/vault.py search --project ob-master-system --scope wiki "공유 지식"
python3 system/scripts/vault.py search --project ob-master-system --scope all "SSOT 승인"
```

Expected:

- Project scope returns only `projects/ob-master-system/`.
- Wiki scope may add `wiki/` but no other project.
- All scope preserves current-project hits above other-project hits.
- Every result includes a path.

- [ ] **Step 9: Run all automated tests**

Run:

```bash
python3 -m unittest discover -s system/tests -v
```

Expected: all tests PASS.

- [ ] **Step 10: Verify Claude-facing configuration manually**

Run:

```bash
./bin/ob ob-master-system
```

Inside Claude Code:

1. Run `/status` and confirm command-line root settings plus current project settings are active.
2. Run `/hooks` and confirm PreToolUse, SessionStart, InstructionsLoaded, PostToolUse, PostToolUseFailure, PermissionDenied, and Stop Hooks appear.
3. Run `/memory` and confirm auto memory is disabled.
4. Invoke `/vault-search 자동 메모리` and confirm cited project paths.
5. Start `/note-promote` on a harmless draft and cancel at the approval prompt; confirm SSOT remains unchanged and the denial/cancel is visible.
6. Exit Claude and inspect `projects/ob-master-system/audit/events/`.

- [ ] **Step 11: Inspect Git and audit evidence**

Before inspection, append one system bootstrap event summarizing the initial build:

```bash
python3 system/scripts/vault.py audit \
  --cwd . \
  --action system.bootstrap \
  --summary "승인된 V1 설계 구현" \
  --target docs/superpowers/plans/2026-07-31-ob-master-claude-code-system-v1.md \
  --result success
```

Run:

```bash
git diff --check
git status --short
python3 -m json.tool .claude/settings.json
```

For every modified knowledge or configuration file, confirm at least one matching project or system audit event exists. Generated `.index/` files must remain ignored by Git.

- [ ] **Step 12: Commit the V1 pilot**

```bash
git add projects/ob-master-system system/tests/test_e2e.py
git commit -m "feat: validate vault system with real pilot"
```

---

## Final Verification Gate

Before claiming V1 complete, run all commands exactly:

```bash
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project ob-master-system
python3 system/scripts/vault.py search --project ob-master-system --scope project "Markdown 원본"
git diff --check
git status --short
git log --oneline --decorate -8
```

Required evidence:

- All automated tests pass.
- Doctor has no FAIL.
- Search’s first hit is inside `projects/ob-master-system/`.
- Git diff check prints nothing.
- Worktree is clean.
- Commit history shows one focused commit per task.

## Official References

- Claude Code settings and precedence: <https://code.claude.com/docs/en/settings>
- Claude Code CLI `--settings`: <https://code.claude.com/docs/en/cli-usage>
- Claude Code Hooks and `permissionDecision`: <https://code.claude.com/docs/en/hooks>
- Claude Code permissions: <https://code.claude.com/docs/en/permissions>
- Claude Code Skills discovery: <https://code.claude.com/docs/en/slash-commands>
- Claude Code memory behavior: <https://code.claude.com/docs/en/memory>
