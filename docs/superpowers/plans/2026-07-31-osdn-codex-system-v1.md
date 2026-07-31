# osdn_codex Codex Knowledge System V1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Markdown-first Codex operating system in `osdn_codex` with project-isolated retrieval, native nested Codex settings, approval-gated SSOT and system changes, append-only audit events, and one-command diagnostics.

**Architecture:** The vault root supplies shared Codex guidance, safe defaults, policies, Skills, templates, and deterministic Python tools. Each project is a capsule with its own `AGENTS.md`, `PROJECT.md`, `.codex/config.toml`, knowledge, work, outputs, and audit trail. Markdown is canonical; JSONL catalogs and search indexes are disposable derived files.

**Tech Stack:** Codex CLI 0.146.0 or later, Python 3.11 standard library, POSIX shell, `unittest`, TOML, controlled YAML frontmatter, Markdown, JSONL, Git.

## Global Constraints

- Durable project knowledge, policies, templates, Skills, and project settings live inside this vault.
- Markdown is canonical. Every file under `**/.index/` is disposable and reproducible.
- Use Python 3.11 standard library only. Do not add a package manager, database, vector store, background server, or web UI.
- Use a controlled YAML-frontmatter subset rather than a third-party YAML parser.
- Default retrieval is current-project-only. Wiki and other projects require an explicit global request.
- Keep root and project `AGENTS.md` files at or below 200 lines.
- Keep Codex Memories disabled in the root configuration.
- Root `.codex/config.toml` sets sandbox, approval, Hooks, and MCP defaults. Project `.codex/config.toml` can only tune allowed project-level settings.
- SSOT, `AGENTS.md`, `system/`, and `.codex/` changes require an explicit user approval in the Codex conversation before the write command is run.
- Deleted files, bulk moves, external sends, MCP writes, and Git push require a separate explicit approval.
- Meaningful writes must create a valid audit event. The audit logger's own append is exempt to prevent recursion.
- Audit events never contain full conversations, full document bodies, long tool output, passwords, tokens, or API keys.
- Existing deleted Claude-oriented documents are user changes and must remain unstaged unless the user separately asks to restore or commit their deletion.

---

## File Map

| File or directory | Responsibility |
|---|---|
| `AGENTS.md` | Always-loaded vault constitution and Context Ladder. |
| `.codex/config.toml` | Root Codex sandbox, approval, memory, web-search, and Hook configuration. |
| `bin/osdn` | Validate a project ID, run quick diagnostics, then start Codex in that project. |
| `.agents/skills/*/SKILL.md` | Human-facing common workflows. |
| `system/policies/*.md` | Detailed SSOT, search, audit, security, and Git policies. |
| `system/templates/project/` | Exact seed files and empty directories for a new project capsule. |
| `system/scripts/vault.py` | Stable CLI entry point for deterministic vault actions. |
| `system/scripts/vault_ops/metadata.py` | Controlled frontmatter and Markdown title parsing. |
| `system/scripts/vault_ops/project.py` | Project ID validation, template copying, project creation. |
| `system/scripts/vault_ops/config_policy.py` | Root/project Codex TOML policy validation. |
| `system/scripts/vault_ops/indexer.py` | Rebuildable JSONL catalog creation and loading. |
| `system/scripts/vault_ops/search.py` | Context-Ladder scoped document ranking. |
| `system/scripts/vault_ops/audit.py` | Redacted append-only JSONL event routing and validation. |
| `system/scripts/vault_ops/doctor.py` | Structure, metadata, links, config, Skill, audit, index, secret, and Git diagnostics. |
| `system/scripts/hook.py` | Codex `PreToolUse` protection and `PostToolUse` audit adapter. |
| `system/tests/` | Unit, integration, policy, launcher, Hook, and end-to-end tests. |
| `wiki/INDEX.md` | Small navigation map for shared knowledge. |
| `projects/osdn-system/` | First pilot project that validates the operating system itself. |

## Stable Interfaces

Every task after the defining task uses these names unchanged.

| Module | Symbol | Exact contract |
|---|---|---|
| `metadata.py` | `Document` | Frozen dataclass with `path: Path`, `title: str`, `doc_type: str`, `status: str`, immutable string tuples for `tags` and `sources`, nullable strings for `updated` and `last_verified`, and `body: str`. |
| `metadata.py` | `ProjectManifest` | Frozen dataclass with `path: Path`, `project_id: str`, `status: str`, `project_type: str`, `updated: str`, `default_search_scope: str`, and immutable string tuples for `active_skills` and `validation`. |
| `metadata.py` | `parse_frontmatter(text: str)` | Returns `tuple[dict[str, object], str]` containing controlled frontmatter and body. |
| `metadata.py` | `parse_document(path: Path)` | Returns a validated `Document`. |
| `metadata.py` | `parse_project_manifest(path: Path)` | Returns a validated `ProjectManifest`. |
| `metadata.py` | `iter_markdown(roots: Sequence[Path])` | Yields Markdown `Path` values from the supplied roots. |
| `project.py` | `validate_project_id(project_id: str)` | Returns `None` or raises `ValueError` for an unsafe project identifier. |
| `project.py` | `create_project(vault_root: Path, project_id: str, title: str, created_date: date | None = None)` | Returns the newly created project `Path`. |
| `config_policy.py` | `validate_project_config(vault_root: Path, project_dir: Path)` | Returns `list[str]` of policy errors; an empty list means valid. |
| `indexer.py` | `build_catalog(roots: Sequence[Path], output_path: Path)` | Returns ordered `list[dict[str, object]]` and writes JSONL at `output_path`. |
| `indexer.py` | `load_catalog(path: Path)` | Returns `list[dict[str, object]]` from a valid catalog. |
| `search.py` | `SearchHit` | Frozen dataclass with `path: Path`, `title: str`, `doc_type: str`, `status: str`, `score: int`, and `excerpt: str`. |
| `search.py` | `search_documents(vault_root: Path, project_id: str, query: str, scope: str = "project", limit: int = 5)` | Returns ranked `list[SearchHit]`. |
| `audit.py` | `AuditEvent` | Frozen dataclass with required fields `time`, `project`, `action`, `summary`, `result` and optional `target`, `sources`, `approval`, `validation`, `commit`. |
| `audit.py` | `audit_path_for(vault_root: Path, cwd: Path, timestamp: datetime)` | Returns the monthly audit JSONL `Path`. |
| `audit.py` | `append_event(vault_root: Path, cwd: Path, event: AuditEvent)` | Appends one validated, redacted event and returns its `Path`. |
| `audit.py` | `validate_event(data: Mapping[str, object])` | Returns `list[str]` of validation errors. |
| `doctor.py` | `Diagnostic` | Frozen dataclass with `check: str`, `status: str`, `path: str`, and `message: str`. |
| `doctor.py` | `run_doctor(vault_root: Path, project_id: str | None = None, quick: bool = False)` | Returns `list[Diagnostic]`. |

## Task 1: Controlled Metadata and Project Manifest Parser

**Files:**

- Create: `system/scripts/__init__.py`
- Create: `system/scripts/vault_ops/__init__.py`
- Create: `system/scripts/vault_ops/metadata.py`
- Create: `system/tests/__init__.py`
- Create: `system/tests/test_metadata.py`

**Interfaces:**

- Produces `Document`, `ProjectManifest`, `parse_frontmatter`, `parse_document`, `parse_project_manifest`, and `iter_markdown`.
- Consumes UTF-8 Markdown files with a frontmatter block beginning on the first line.
- Accepts only string scalars, bracket lists, and indented dash lists in frontmatter.

- [ ] **Step 1: Write parser tests before the implementation.**

```python
# system/tests/test_metadata.py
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
```

- [ ] **Step 2: Run the tests and confirm imports fail.**

Run: `python3 -m unittest system.tests.test_metadata -v`

Expected: `ModuleNotFoundError` for `system.scripts.vault_ops.metadata`.

- [ ] **Step 3: Implement the controlled parser with no general YAML dependency.**

```python
# Required behavior in system/scripts/vault_ops/metadata.py
def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    if not text.startswith("---\n"):
        raise ValueError("frontmatter must begin on line 1")
    lines = text.splitlines(keepends=True)
    end_index = next((i for i, line in enumerate(lines[1:], 1) if line == "---\n"), None)
    if end_index is None:
        raise ValueError("frontmatter closing delimiter is missing")
    data: dict[str, object] = {}
    active_list: str | None = None
    for raw in lines[1:end_index]:
        line = raw.rstrip("\n")
        if line.startswith("  - "):
            if active_list is None:
                raise ValueError("list item has no key")
            values = data[active_list]
            if not isinstance(values, list):
                raise ValueError("list item follows a scalar")
            values.append(_scalar(line[4:]))
            continue
        if line.startswith("  "):
            raise ValueError("nested mappings are not supported")
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        value = raw_value.strip()
        if not key or key in data:
            raise ValueError(f"invalid or duplicate key: {key}")
        if not value:
            data[key] = []
            active_list = key
        else:
            data[key] = _scalar(value)
            active_list = None
    return data, "".join(lines[end_index + 1:])
```

Implement `_scalar` to unquote matching single or double quotes, split bracket lists on commas after trimming whitespace, reject booleans and mappings, and otherwise return a string. Implement `parse_document` to require a first-level Markdown heading, convert list fields to tuples, and reject an SSOT without at least one source. Implement `parse_project_manifest` to require all seven project metadata keys and require `default_search_scope == "project"`.

- [ ] **Step 4: Run the parser tests.**

Run: `python3 -m unittest system.tests.test_metadata -v`

Expected: all three tests pass.

- [ ] **Step 5: Commit the parser.**

```bash
git add system/scripts/__init__.py system/scripts/vault_ops/__init__.py system/scripts/vault_ops/metadata.py system/tests/__init__.py system/tests/test_metadata.py
git commit -m "feat: parse vault metadata"
```

## Task 2: Project Template and Safe Project Creation

**Files:**

- Create: `system/templates/note.md`
- Create: `system/templates/ssot.md`
- Create: `system/templates/project/AGENTS.md`
- Create: `system/templates/project/PROJECT.md`
- Create: `system/templates/project/.codex/config.toml`
- Create: `system/templates/project/.agents/skills/.gitkeep`
- Create: `system/templates/project/inbox/.gitkeep`
- Create: `system/templates/project/ssot/.gitkeep`
- Create: `system/templates/project/notes/.gitkeep`
- Create: `system/templates/project/sources/.gitkeep`
- Create: `system/templates/project/work/.gitkeep`
- Create: `system/templates/project/outputs/.gitkeep`
- Create: `system/templates/project/audit/.gitkeep`
- Create: `system/templates/project/.index/.gitkeep`
- Create: `system/scripts/vault_ops/project.py`
- Create: `system/scripts/vault_ops/cli.py`
- Create: `system/scripts/vault.py`
- Create: `system/tests/test_project.py`
- Modify: `.gitignore`

**Interfaces:**

- Consumes `ProjectManifest` conventions and the project template directory.
- Produces `create_project(vault_root, project_id, title, created_date)` and `python3 system/scripts/vault.py new ID --title TITLE`.
- Project IDs match `[a-z0-9]+(?:-[a-z0-9]+)*`.

- [ ] **Step 1: Write project creation tests.**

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
        (root / "projects").mkdir()
        return root

    def test_creates_complete_project_capsule(self) -> None:
        root = self.make_vault()
        project = create_project(root, "alpha-project", "Alpha Project", date(2026, 7, 31))
        self.assertEqual(project, root / "projects" / "alpha-project")
        self.assertTrue((project / "PROJECT.md").is_file())
        self.assertTrue((project / "AGENTS.md").is_file())
        self.assertTrue((project / ".codex" / "config.toml").is_file())
        self.assertTrue((project / ".agents" / "skills").is_dir())
        self.assertIn("id: alpha-project", (project / "PROJECT.md").read_text(encoding="utf-8"))

    def test_rejects_invalid_or_existing_project_ids(self) -> None:
        root = self.make_vault()
        for value in ("Alpha", "../alpha", "alpha_1", "-alpha", "alpha-"):
            with self.assertRaises(ValueError):
                validate_project_id(value)
        create_project(root, "alpha", "Alpha", date(2026, 7, 31))
        with self.assertRaises(FileExistsError):
            create_project(root, "alpha", "Alpha", date(2026, 7, 31))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the test and confirm project creation is absent.**

Run: `python3 -m unittest system.tests.test_project -v`

Expected: `ModuleNotFoundError` for `system.scripts.vault_ops.project`.

- [ ] **Step 3: Create templates with only the approved contract.**

Use these exact seed fragments.

```markdown
<!-- system/templates/project/PROJECT.md -->
---
id: __PROJECT_ID__
status: active
type: __PROJECT_TYPE__
updated: __DATE__
default_search_scope: project
active_skills: []
validation: []
---
# __TITLE__

## 목적

## 현재 상태

## 핵심 SSOT

## 다음 행동
```

```toml
# system/templates/project/.codex/config.toml
model_reasoning_effort = "medium"

[tools]
web_search = false
```

```markdown
<!-- system/templates/note.md -->
---
type: note
status: draft
tags: []
sources: []
updated: __DATE__
---
# __TITLE__
```

```markdown
<!-- system/templates/ssot.md -->
---
type: ssot
status: approved
last_verified: __DATE__
sources: []
---
# __TITLE__
```

- [ ] **Step 4: Implement atomic template copy and CLI dispatch.**

```python
# Required behavior in system/scripts/vault_ops/project.py
PROJECT_ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")

def validate_project_id(project_id: str) -> None:
    if not PROJECT_ID_RE.fullmatch(project_id):
        raise ValueError("project id must use lowercase letters, digits, and single hyphens")

def create_project(vault_root: Path, project_id: str, title: str, created_date: date | None = None) -> Path:
    validate_project_id(project_id)
    project_dir = vault_root / "projects" / project_id
    if project_dir.exists():
        raise FileExistsError(project_dir)
    template = vault_root / "system" / "templates" / "project"
    stamp = (created_date or date.today()).isoformat()
    shutil.copytree(template, project_dir)
    for path in project_dir.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".toml"}:
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace("__PROJECT_ID__", project_id).replace("__TITLE__", title).replace("__DATE__", stamp).replace("__PROJECT_TYPE__", "software"), encoding="utf-8")
    return project_dir
```

`vault.py` must resolve the vault root from its own path, call the CLI dispatcher, print a relative project path on success, and return exit status `2` for invalid user input. Add `**/.index/`, Python bytecode, local environment files, common dependency directories, and build directories to `.gitignore`; do not add `projects/` or `outputs/` to `.gitignore`.

- [ ] **Step 5: Run project and parser tests together.**

Run: `python3 -m unittest system.tests.test_metadata system.tests.test_project -v`

Expected: all five tests pass.

- [ ] **Step 6: Commit project creation.**

```bash
git add .gitignore system/templates system/scripts/vault.py system/scripts/vault_ops/project.py system/scripts/vault_ops/cli.py system/tests/test_project.py
git commit -m "feat: create project capsules"
```

## Task 3: Native Codex Settings Policy and Project Launcher

**Files:**

- Create: `.codex/config.toml`
- Create: `bin/osdn`
- Create: `system/scripts/vault_ops/config_policy.py`
- Create: `system/tests/test_config_policy.py`
- Create: `system/tests/test_launcher.py`

**Interfaces:**

- Consumes root `.codex/config.toml`, project `.codex/config.toml`, and `validate_project_id`.
- Produces `validate_project_config(vault_root, project_dir) -> list[str]` and `./bin/osdn PROJECT_ID [codex-options]`.
- A clean result is `[]`; any returned string is a user-facing policy violation.

- [ ] **Step 1: Write configuration policy and launcher tests.**

```python
# system/tests/test_config_policy.py
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.config_policy import validate_project_config


class ConfigPolicyTests(unittest.TestCase):
    def make_project(self, content: str) -> tuple[Path, Path]:
        root = Path(tempfile.mkdtemp())
        (root / ".codex").mkdir()
        (root / ".codex" / "config.toml").write_text('sandbox_mode = "workspace-write"\n', encoding="utf-8")
        project = root / "projects" / "alpha" / ".codex"
        project.mkdir(parents=True)
        (project / "config.toml").write_text(content, encoding="utf-8")
        return root, project.parent

    def test_allows_project_tuning_keys(self) -> None:
        root, project = self.make_project('model_reasoning_effort = "high"\n[tools]\nweb_search = true\n')
        self.assertEqual(validate_project_config(root, project), [])

    def test_rejects_safety_and_new_mcp_keys(self) -> None:
        root, project = self.make_project('sandbox_mode = "danger-full-access"\n[mcp_servers.new]\ncommand = "python3"\n')
        errors = validate_project_config(root, project)
        self.assertTrue(any("sandbox_mode" in error for error in errors))
        self.assertTrue(any("mcp_servers.new" in error for error in errors))
```

```python
# system/tests/test_launcher.py
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]


class LauncherTests(unittest.TestCase):
    def make_vault(self) -> tuple[Path, Path]:
        root = Path(tempfile.mkdtemp())
        (root / "bin").mkdir()
        launcher = root / "bin" / "osdn"
        launcher.write_text((REPO / "bin" / "osdn").read_text(encoding="utf-8"), encoding="utf-8")
        launcher.chmod(launcher.stat().st_mode | stat.S_IXUSR)
        vault_script = root / "system" / "scripts" / "vault.py"
        vault_script.parent.mkdir(parents=True)
        vault_script.write_text("import sys\\nraise SystemExit(0)\\n", encoding="utf-8")
        (root / "projects" / "alpha").mkdir(parents=True)
        (root / "projects" / "alpha" / "PROJECT.md").write_text("---\nid: alpha\nstatus: active\ntype: software\nupdated: 2026-07-31\ndefault_search_scope: project\nactive_skills: []\nvalidation: []\n---\n# Alpha\n", encoding="utf-8")
        fake_bin = root / "fake-bin"
        fake_bin.mkdir()
        fake = fake_bin / "codex"
        fake.write_text("#!/usr/bin/env python3\nimport json, os, pathlib, sys\npathlib.Path(os.environ['OSDN_CAPTURE']).write_text(json.dumps(sys.argv[1:]))\n", encoding="utf-8")
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        return root, fake_bin

    def test_launcher_sets_project_with_cd_flag(self) -> None:
        root, fake_bin = self.make_vault()
        capture = root / "capture.json"
        env = os.environ | {"PATH": f"{fake_bin}:{os.environ['PATH']}", "OSDN_CAPTURE": str(capture), "OSDN_SKIP_DOCTOR": "1"}
        result = subprocess.run([str(root / "bin" / "osdn"), "alpha", "--model", "test-model"], env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(capture.read_text(encoding="utf-8")), ["-C", str(root / "projects" / "alpha"), "--model", "test-model"])
```

- [ ] **Step 2: Run tests and confirm the missing modules and launcher fail.**

Run: `python3 -m unittest system.tests.test_config_policy system.tests.test_launcher -v`

Expected: import failure for `config_policy`; the launcher test also fails before `bin/osdn` exists.

- [ ] **Step 3: Create the root Codex configuration.**

```toml
# .codex/config.toml
approval_policy = "on-request"
sandbox_mode = "workspace-write"
project_doc_max_bytes = 32768

[features]
hooks = true
memories = false

[tools]
web_search = false
```

Do not set a provider, API key, model catalog, user profile, telemetry, user-home state location, or an MCP credential in this file.

- [ ] **Step 4: Implement exact project setting policy.**

```python
# Required policy in system/scripts/vault_ops/config_policy.py
ALLOWED_SCALARS = {"model", "model_reasoning_effort"}
ALLOWED_TABLES = {"tools", "skills", "mcp_servers"}
FORBIDDEN_PREFIXES = (
    "approval_policy",
    "sandbox_mode",
    "sandbox_workspace_write",
    "hooks",
    "model_provider",
    "model_providers",
    "openai_base_url",
    "chatgpt_base_url",
    "notify",
    "otel",
    "profile",
    "profiles",
)

def validate_project_config(vault_root: Path, project_dir: Path) -> list[str]:
    config_path = project_dir / ".codex" / "config.toml"
    if not config_path.exists():
        return [f"missing project config: {config_path.relative_to(vault_root)}"]
    data = tomllib.loads(config_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    for key in data:
        if key in FORBIDDEN_PREFIXES:
            errors.append(f"project config may not set {key}")
        elif key not in ALLOWED_SCALARS and key not in ALLOWED_TABLES:
            errors.append(f"project config key is not allowed: {key}")
    tools = data.get("tools", {})
    if not isinstance(tools, dict) or set(tools) - {"web_search"}:
        errors.append("project tools may only set tools.web_search")
    skills = data.get("skills", {})
    if skills and set(skills) - {"config"}:
        errors.append("project skills may only set skills.config")
    return errors
```

Extend this function by reading the root TOML and permitting `mcp_servers.<id>` only when `<id>` exists in the root configuration. Within that project MCP table allow only `enabled`, `enabled_tools`, `disabled_tools`, `default_tools_approval_mode`, and `tools.<tool>.approval_mode`; reject `command`, `url`, `env`, `auth`, `http_headers`, and every unknown key.

- [ ] **Step 5: Implement the minimal POSIX launcher.**

```sh
#!/bin/sh
set -eu

osdn_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

if [ "$#" -lt 1 ]; then
  echo "usage: ./bin/osdn <project-id> [codex-options]" >&2
  exit 2
fi

project_id=$1
shift

python3 "$osdn_root/system/scripts/vault.py" project-check "$project_id"

if [ "${OSDN_SKIP_DOCTOR:-}" != "1" ]; then
  python3 "$osdn_root/system/scripts/vault.py" doctor --project "$project_id" --quick
fi

exec codex -C "$osdn_root/projects/$project_id" "$@"
```

The `project-check` command must validate the ID, directory, `PROJECT.md`, `AGENTS.md`, and `.codex/config.toml`, then call `validate_project_config`. It returns `2` for a user-correctable error.

- [ ] **Step 6: Run launcher and configuration policy tests.**

Run: `python3 -m unittest system.tests.test_config_policy system.tests.test_launcher -v`

Expected: all three tests pass.

- [ ] **Step 7: Commit native settings and launcher.**

```bash
git add .codex/config.toml bin/osdn system/scripts/vault_ops/config_policy.py system/scripts/vault_ops/cli.py system/tests/test_config_policy.py system/tests/test_launcher.py
git commit -m "feat: add Codex project settings and launcher"
```

## Task 4: Rebuildable Catalog and Project-First Search

**Files:**

- Create: `system/scripts/vault_ops/indexer.py`
- Create: `system/scripts/vault_ops/search.py`
- Create: `system/tests/test_search.py`
- Modify: `system/scripts/vault_ops/cli.py`

**Interfaces:**

- Consumes `Document` and Markdown roots.
- Produces `.index/catalog.jsonl` inside a project and returns `SearchHit` values with paths relative to the vault.
- `scope` accepts only `project` and `global`.

- [ ] **Step 1: Write search and scope-order tests.**

```python
# system/tests/test_search.py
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
        self.write(root, "projects/alpha/ssot/pricing.md", "---\ntype: ssot\nstatus: approved\nlast_verified: 2026-07-31\nsources: [\"[[source-a]]\"]\n---\n# 가격 기준\n알파 가격은 10입니다.\n")
        self.write(root, "wiki/concepts/pricing.md", "---\ntype: note\nstatus: verified\ntags: [pricing]\nsources: []\nupdated: 2026-07-31\n---\n# 가격 개념\n공통 가격입니다.\n")
        self.write(root, "projects/beta/notes/pricing.md", "---\ntype: note\nstatus: draft\ntags: [pricing]\nsources: []\nupdated: 2026-07-31\n---\n# 베타 가격\n베타 가격입니다.\n")
        build_catalog([root / "projects" / "alpha", root / "wiki", root / "projects" / "beta"], root / "projects" / "alpha" / ".index" / "catalog.jsonl")
        hits = search_documents(root, "alpha", "가격", scope="project")
        self.assertEqual([hit.path.as_posix() for hit in hits], ["projects/alpha/ssot/pricing.md"])

    def test_global_scope_ranks_approved_project_ssot_first(self) -> None:
        root = Path(tempfile.mkdtemp())
        self.write(root, "projects/alpha/ssot/pricing.md", "---\ntype: ssot\nstatus: approved\nlast_verified: 2026-07-31\nsources: [\"[[source-a]]\"]\n---\n# 가격 기준\n알파 가격은 10입니다.\n")
        self.write(root, "wiki/concepts/pricing.md", "---\ntype: note\nstatus: verified\ntags: [pricing]\nsources: []\nupdated: 2026-07-31\n---\n# 가격 개념\n공통 가격입니다.\n")
        hits = search_documents(root, "alpha", "가격", scope="global")
        self.assertEqual(hits[0].path.as_posix(), "projects/alpha/ssot/pricing.md")
```

- [ ] **Step 2: Run the search test and confirm imports fail.**

Run: `python3 -m unittest system.tests.test_search -v`

Expected: `ModuleNotFoundError` for `indexer`.

- [ ] **Step 3: Implement deterministic catalog records.**

Each JSONL line must contain only these keys in this order: `path`, `title`, `type`, `status`, `tags`, `updated`, `last_verified`. Sort paths lexicographically before writing. Create the parent `.index/` directory, write to a same-directory temporary file, and replace the catalog only after every record has been serialized.

```python
import os

def build_catalog(roots: Sequence[Path], output_path: Path) -> list[dict[str, object]]:
    catalog_root = Path(os.path.commonpath([str(root.resolve()) for root in roots]))
    records: list[dict[str, object]] = []
    for path in sorted(iter_markdown(roots)):
        document = parse_document(path)
        records.append({
            "path": path.relative_to(catalog_root).as_posix(),
            "title": document.title,
            "type": document.doc_type,
            "status": document.status,
            "tags": list(document.tags),
            "updated": document.updated,
            "last_verified": document.last_verified,
        })
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(".tmp")
    temporary.write_text("".join(json.dumps(record, ensure_ascii=False, sort_keys=False) + "\n" for record in records), encoding="utf-8")
    temporary.replace(output_path)
    return records
```

- [ ] **Step 4: Implement project-first ranking and `rg` fallback.**

Assign points independently and sort by descending score then ascending relative path.

| Match | Points |
|---|---:|
| current-project document | 100 |
| approved SSOT | 50 |
| verified note | 25 |
| title contains query | 20 |
| tag equals query token | 10 |
| body contains query | 5 |
| Wiki document in global mode | 0 |
| other-project document in global mode | -25 |

When a catalog is missing or JSONL parsing fails, search Markdown directly, rebuild the affected current-project catalog, and include a diagnostic string in CLI output. Do not silently use an index from a different project.

- [ ] **Step 5: Add `index` and `search` CLI commands, then run tests.**

Run: `python3 -m unittest system.tests.test_search -v`

Expected: both tests pass.

- [ ] **Step 6: Commit catalog and search.**

```bash
git add system/scripts/vault_ops/indexer.py system/scripts/vault_ops/search.py system/scripts/vault_ops/cli.py system/tests/test_search.py
git commit -m "feat: add project-first vault search"
```

## Task 5: Redacted Append-Only Audit Events

**Files:**

- Create: `system/scripts/vault_ops/audit.py`
- Create: `system/tests/test_audit.py`
- Modify: `system/scripts/vault_ops/cli.py`

**Interfaces:**

- Produces `AuditEvent`, `audit_path_for`, `append_event`, and `validate_event`.
- Routes project events to `projects/<id>/audit/YYYY-MM.jsonl`; all other events go to `system/audit/YYYY-MM.jsonl`.
- Returns errors instead of writing invalid events.

- [ ] **Step 1: Write audit routing, validation, and redaction tests.**

```python
# system/tests/test_audit.py
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.audit import AuditEvent, append_event, audit_path_for, ensure_audit_ready, validate_event


class AuditTests(unittest.TestCase):
    def test_routes_project_event_to_monthly_jsonl(self) -> None:
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha" / "work"
        cwd.mkdir(parents=True)
        when = datetime(2026, 7, 31, 7, 0, tzinfo=timezone.utc)
        path = audit_path_for(root, cwd, when)
        self.assertEqual(path.relative_to(root).as_posix(), "projects/alpha/audit/2026-07.jsonl")

    def test_appends_redacted_event_without_body_or_token(self) -> None:
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha"
        cwd.mkdir(parents=True)
        event = AuditEvent("2026-07-31T16:20:00+09:00", "alpha", "file.write", "saved sk-abcdefghijklmnopqrstuvwxyz123456", "success", target="notes/a.md")
        path = append_event(root, cwd, event)
        row = json.loads(path.read_text(encoding="utf-8"))
        self.assertNotIn("sk-abcdefghijklmnopqrstuvwxyz123456", json.dumps(row))
        self.assertEqual(row["target"], "notes/a.md")

    def test_rejects_missing_required_fields(self) -> None:
        self.assertIn("time is required", validate_event({"project": "alpha"}))

    def test_audit_readiness_creates_project_audit_directory(self) -> None:
        root = Path(tempfile.mkdtemp())
        cwd = root / "projects" / "alpha" / "notes"
        cwd.mkdir(parents=True)
        ensure_audit_ready(root, cwd)
        self.assertTrue((root / "projects" / "alpha" / "audit").is_dir())
```

- [ ] **Step 2: Run the tests and confirm imports fail.**

Run: `python3 -m unittest system.tests.test_audit -v`

Expected: `ModuleNotFoundError` for `audit`.

- [ ] **Step 3: Implement validation, redaction, and atomic append.**

Use the exact required fields `time`, `project`, `action`, `summary`, and `result`. Permit optional `target`, `sources`, `approval`, `validation`, and `commit`. Redact values matching `sk-[A-Za-z0-9_-]{16,}`, `AKIA[0-9A-Z]{16}`, `ghp_[A-Za-z0-9]{20,}`, and assignments whose key name contains `TOKEN`, `SECRET`, `PASSWORD`, or `API_KEY` case-insensitively.

```python
def append_event(vault_root: Path, cwd: Path, event: AuditEvent) -> Path:
    timestamp = datetime.fromisoformat(event.time)
    destination = audit_path_for(vault_root, cwd, timestamp)
    destination.parent.mkdir(parents=True, exist_ok=True)
    data = _redact(asdict(event))
    errors = validate_event(data)
    if errors:
        raise ValueError("; ".join(errors))
    with destination.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return destination
```

Also implement `ensure_audit_ready(vault_root: Path, cwd: Path) -> None`. It must calculate the current monthly destination, create the parent directory when absent, and raise `OSError` when the parent directory is not writable. A pre-write Hook uses this function to prevent an unlogged meaningful change. Do not add a global roll-up log. Do not add full command text or tool output to an event.

- [ ] **Step 4: Add `audit` CLI command and run the tests.**

Run: `python3 -m unittest system.tests.test_audit -v`

Expected: all four tests pass.

- [ ] **Step 5: Commit audit logging.**

```bash
git add system/scripts/vault_ops/audit.py system/scripts/vault_ops/cli.py system/tests/test_audit.py
git commit -m "feat: add redacted vault audit events"
```

## Task 6: Codex Hooks for Protected Paths and Write Auditing

**Files:**

- Create: `system/scripts/hook.py`
- Modify: `.codex/config.toml`
- Create: `system/tests/test_hooks.py`

**Interfaces:**

- Consumes one Codex Hook JSON object from standard input.
- `pre` writes a deny response to standard output for direct protected-path edits.
- `post` appends a minimal audit event for `apply_patch` and write-like Bash actions.

- [ ] **Step 1: Write Hook adapter tests with literal Codex payloads.**

```python
# system/tests/test_hooks.py
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from system.scripts import hook


class HookTests(unittest.TestCase):
    def test_pre_hook_blocks_direct_ssot_apply_patch(self) -> None:
        payload = {
            "cwd": "/vault/projects/alpha",
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Begin Patch\n*** Update File: ssot/customer.md\n*** End Patch"},
        }
        response = hook.pre_tool_use(payload)
        self.assertEqual(response["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_pre_hook_allows_regular_note_patch(self) -> None:
        payload = {
            "cwd": "/vault/projects/alpha",
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Begin Patch\n*** Add File: notes/new.md\n*** End Patch"},
        }
        with patch.object(hook, "ensure_audit_ready", return_value=None):
            self.assertEqual(hook.pre_tool_use(payload), {})

    def test_pre_hook_blocks_write_when_audit_is_unavailable(self) -> None:
        payload = {
            "cwd": "/vault/projects/alpha",
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Begin Patch\n*** Update File: notes/new.md\n*** End Patch"},
        }
        with patch.object(hook, "ensure_audit_ready", side_effect=OSError("audit unavailable")):
            response = hook.pre_tool_use(payload)
        self.assertEqual(response["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("audit", response["hookSpecificOutput"]["permissionDecisionReason"])

    def test_post_hook_uses_target_paths_not_patch_body(self) -> None:
        root = Path(tempfile.mkdtemp())
        (root / "projects" / "alpha").mkdir(parents=True)
        payload = {
            "cwd": str(root / "projects" / "alpha"),
            "tool_name": "apply_patch",
            "tool_input": {"command": "*** Begin Patch\n*** Update File: notes/new.md\n+secret body\n*** End Patch"},
            "tool_response": {"result": "ok"},
        }
        with patch.object(hook, "find_vault_root", return_value=root):
            event = hook.post_tool_use(payload)
        self.assertEqual(event.target, "notes/new.md")
        self.assertNotIn("secret body", event.summary)
```

- [ ] **Step 2: Run Hook tests and confirm imports fail.**

Run: `python3 -m unittest system.tests.test_hooks -v`

Expected: import failure for `system.scripts.hook`.

- [ ] **Step 3: Implement protected-path detection.**

For `apply_patch`, extract only lines matching `*** Add File:`, `*** Update File:`, `*** Delete File:`, and `*** Move to:`. Normalize paths with `PurePosixPath` and reject a path if it is exactly or beneath any of these names: `ssot`, `system`, `.codex`, `AGENTS.md`, or `PROJECT.md` when it is the root project control file.

For Bash, inspect the command only for an explicit path token under those protected locations. Deny direct writes, deletes, and moves to protected paths. Allow `promote` only when the command contains both `system/scripts/vault.py promote` and `--approval user`, because the `note-promote` Skill issues it only after collecting user approval. Before allowing any `apply_patch` or write-like Bash action, call `ensure_audit_ready`; return `deny("audit unavailable: <reason>")` if it raises `OSError`.

```python
def deny(reason: str) -> dict[str, object]:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
```

- [ ] **Step 4: Implement post-write event classification.**

`apply_patch` always produces `action="file.write"` with a comma-separated target list. Bash produces `action="command.write"` only when the command contains one of `>`, `>>`, `mv `, `rm `, `cp `, `mkdir `, `git commit`, or `git add`; otherwise return no event. For a non-zero Bash response, use `action="command.fail"` and `result="failure"`. Summaries contain the tool name, result, and target paths only.

- [ ] **Step 5: Register the two Hook events in the root configuration.**

```toml
[[hooks.PreToolUse]]
matcher = "^(Bash|apply_patch)$"

[[hooks.PreToolUse.hooks]]
type = "command"
command = 'python3 "$(git rev-parse --show-toplevel)/system/scripts/hook.py" pre'
timeout = 30
statusMessage = "Checking protected vault paths"

[[hooks.PostToolUse]]
matcher = "^(Bash|apply_patch)$"

[[hooks.PostToolUse.hooks]]
type = "command"
command = 'python3 "$(git rev-parse --show-toplevel)/system/scripts/hook.py" post'
timeout = 30
statusMessage = "Recording vault activity"
```

- [ ] **Step 6: Run Hook tests and verify the Hook configuration with Codex.**

Run: `python3 -m unittest system.tests.test_hooks -v`

Expected: all four tests pass.

Run: `codex -C /Users/hejjoon/Workspace/osdn_codex doctor --summary`

Expected: Codex parses the repository configuration without unknown-key errors. If Codex requests Hook trust, review the displayed root Hook paths and trust only `system/scripts/hook.py` after inspecting it.

- [ ] **Step 7: Commit Hooks.**

```bash
git add .codex/config.toml system/scripts/hook.py system/tests/test_hooks.py
git commit -m "feat: protect vault paths and audit writes"
```

## Task 7: Vault Doctor and Policy Diagnostics

**Files:**

- Create: `system/scripts/vault_ops/doctor.py`
- Create: `system/tests/test_doctor.py`
- Modify: `system/scripts/vault_ops/cli.py`

**Interfaces:**

- Consumes all stable interfaces from Tasks 1 through 6.
- Produces `Diagnostic` records with `status` equal to `pass`, `warn`, or `fail`.
- `quick=True` checks project existence, manifest, AGENTS, project config, and config policy only.

- [ ] **Step 1: Write diagnostics tests.**

```python
# system/tests/test_doctor.py
from pathlib import Path
import tempfile
import unittest

from system.scripts.vault_ops.doctor import run_doctor


class DoctorTests(unittest.TestCase):
    def make_vault(self) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / ".codex").mkdir()
        (root / ".codex" / "config.toml").write_text('sandbox_mode = "workspace-write"\n', encoding="utf-8")
        project = root / "projects" / "alpha"
        (project / ".codex").mkdir(parents=True)
        (project / ".codex" / "config.toml").write_text('model_reasoning_effort = "medium"\n', encoding="utf-8")
        (project / "AGENTS.md").write_text("# Alpha rules\n", encoding="utf-8")
        (project / "PROJECT.md").write_text("---\nid: alpha\nstatus: active\ntype: software\nupdated: 2026-07-31\ndefault_search_scope: project\nactive_skills: []\nvalidation: []\n---\n# Alpha\n", encoding="utf-8")
        for name in ("inbox", "ssot", "notes", "sources", "work", "outputs", "audit", ".index"):
            (project / name).mkdir()
        return root

    def test_quick_doctor_passes_complete_capsule(self) -> None:
        root = self.make_vault()
        results = run_doctor(root, "alpha", quick=True)
        self.assertFalse([item for item in results if item.status == "fail"], results)

    def test_doctor_rejects_forbidden_project_sandbox(self) -> None:
        root = self.make_vault()
        config = root / "projects" / "alpha" / ".codex" / "config.toml"
        config.write_text('sandbox_mode = "danger-full-access"\n', encoding="utf-8")
        results = run_doctor(root, "alpha")
        self.assertTrue(any(item.check == "config" and item.status == "fail" for item in results))
```

- [ ] **Step 2: Run doctor tests and confirm imports fail.**

Run: `python3 -m unittest system.tests.test_doctor -v`

Expected: `ModuleNotFoundError` for `doctor`.

- [ ] **Step 3: Implement all named checks.**

Implement these checks as separate functions returning zero or more `Diagnostic` records:

| Function | Failure condition |
|---|---|
| `_check_structure` | Missing required root or project file or directory. |
| `_check_metadata` | Invalid controlled frontmatter, missing SSOT sources, or malformed project manifest. |
| `_check_links` | A `[[target]]` cannot resolve to an existing Markdown basename inside the current project or Wiki. |
| `_check_config` | TOML parse failure, missing root safety values, or any `validate_project_config` error. |
| `_check_skills` | Missing `name` or `description` frontmatter in any `SKILL.md`, duplicate skill names in one scope, or a root `AGENTS.md` above 200 lines. |
| `_check_audit` | Non-JSON line, invalid event field, or a missing audit directory. |
| `_check_index` | Rebuilding a project catalog twice yields byte-identical JSONL. |
| `_check_secrets` | A Git-tracked text file matches a token pattern from Task 5. |
| `_check_git` | `**/.index/` is not ignored or generated dependency paths are tracked. |

`run_doctor(vault_root, project_id, quick=True)` invokes only structure, metadata, and config checks. Full doctor invokes every check in the table.

- [ ] **Step 4: Add `doctor` CLI output and run its tests.**

Print one tab-separated row per diagnostic as `STATUS\tCHECK\tPATH\tMESSAGE`. Return status `0` with no failures, `1` with failures, and `2` for an invalid CLI argument.

Run: `python3 -m unittest system.tests.test_doctor -v`

Expected: both tests pass.

- [ ] **Step 5: Commit diagnostics.**

```bash
git add system/scripts/vault_ops/doctor.py system/scripts/vault_ops/cli.py system/tests/test_doctor.py
git commit -m "feat: add vault diagnostics"
```

## Task 8: Codex Guidance, Policies, and Common Skills

**Files:**

- Create: `AGENTS.md`
- Create: `wiki/INDEX.md`
- Create: `system/policies/search.md`
- Create: `system/policies/ssot.md`
- Create: `system/policies/audit.md`
- Create: `system/policies/security.md`
- Create: `system/policies/git.md`
- Create: `.agents/skills/project-new/SKILL.md`
- Create: `.agents/skills/project-enter/SKILL.md`
- Create: `.agents/skills/vault-search/SKILL.md`
- Create: `.agents/skills/note-promote/SKILL.md`
- Create: `.agents/skills/vault-doctor/SKILL.md`
- Create: `system/tests/test_guidance.py`

**Interfaces:**

- Consumes `vault.py` commands from Tasks 2 through 7.
- Produces task-discoverable Skills and a compact `AGENTS.md` that routes Codex to Skills and policies.

- [ ] **Step 1: Write documentation contract tests.**

```python
# system/tests/test_guidance.py
from pathlib import Path
import shutil
import subprocess
import unittest

REPO = Path(__file__).resolve().parents[2]


class GuidanceTests(unittest.TestCase):
    def run_vault(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["python3", "system/scripts/vault.py", *args], cwd=REPO, text=True, capture_output=True)

    def test_root_agents_is_small_and_routes_to_context_ladder(self) -> None:
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 200)
        self.assertIn("PROJECT.md", text)
        self.assertIn("SSOT", text)
        self.assertIn("전체 볼트", text)

    def test_common_skills_have_required_metadata(self) -> None:
        names = {"project-new", "project-enter", "vault-search", "note-promote", "vault-doctor"}
        for name in names:
            text = (REPO / ".agents" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: "))
            self.assertIn("description:", text)

    def test_promote_requires_approval_and_records_audit(self) -> None:
        project = REPO / "projects" / "promotion-test"
        self.addCleanup(lambda: shutil.rmtree(project, ignore_errors=True))
        created = self.run_vault("new", "promotion-test", "--title", "Promotion test")
        self.assertEqual(created.returncode, 0, created.stderr)
        source = project / "notes" / "claim.md"
        source.write_text("---\ntype: note\nstatus: draft\ntags: [test]\nsources: [\"[[evidence]]\"]\nupdated: 2026-07-31\n---\n# Claim\nApproved claim.\n", encoding="utf-8")
        denied = self.run_vault("promote", "--project", "promotion-test", "--source", "notes/claim.md", "--target", "ssot/claim.md")
        self.assertEqual(denied.returncode, 2)
        approved = self.run_vault("promote", "--project", "promotion-test", "--source", "notes/claim.md", "--target", "ssot/claim.md", "--approval", "user")
        self.assertEqual(approved.returncode, 0, approved.stderr)
        self.assertIn("status: approved", (project / "ssot" / "claim.md").read_text(encoding="utf-8"))
        self.assertIn('\"action\":\"ssot.update\"', next((project / "audit").glob("*.jsonl")).read_text(encoding="utf-8"))
```

- [ ] **Step 2: Run guidance tests and confirm required files are absent.**

Run: `python3 -m unittest system.tests.test_guidance -v`

Expected: `FileNotFoundError` for `AGENTS.md`.

- [ ] **Step 3: Write the root `AGENTS.md` in fewer than 200 lines.**

It must contain these exact operational rules in Korean:

1. Work in the current project unless the user explicitly asks for Wiki or global scope.
2. Read root and project `AGENTS.md`, then `PROJECT.md`, then relevant SSOT before notes.
3. Do not read entire folders; use `vault-search` and stop when evidence is sufficient.
4. Cite major SSOT, note, and source paths in results.
5. Ask for approval before changing SSOT, any `AGENTS.md`, `system/`, or `.codex/`.
6. Use `note-promote` for SSOT changes and `vault-doctor` before a Git checkpoint.
7. Never put secrets, full chat transcripts, or full command output in the vault audit log.
8. Treat `work/` as the working original, `outputs/` as reviewable deliverables, and `.index/` as disposable.

- [ ] **Step 4: Write policy files and five Skills with explicit commands.**

Each Skill frontmatter uses `name` and `description`. Its body must invoke the exact CLI command below.

| Skill | Required command and behavior |
|---|---|
| `project-new` | `python3 "$(git rev-parse --show-toplevel)/system/scripts/vault.py" new <id> --title <title>`; run quick doctor; show created path. |
| `project-enter` | Read `PROJECT.md`; run `python3 "$(git rev-parse --show-toplevel)/system/scripts/vault.py" doctor --project <id> --quick`; list active Skills and key SSOT paths. |
| `vault-search` | `python3 "$(git rev-parse --show-toplevel)/system/scripts/vault.py" search --project <id> --scope project --query <query>`; only add `--scope global` after an explicit global request. |
| `note-promote` | Display existing SSOT, draft note, sources, and exact proposed diff; wait for the word `승인`; invoke `python3 "$(git rev-parse --show-toplevel)/system/scripts/vault.py" promote --project <id> --source <note> --target <ssot> --approval user`; report the audit path. |
| `vault-doctor` | `python3 "$(git rev-parse --show-toplevel)/system/scripts/vault.py" doctor [--project <id>]`; report each failure and do not commit while any exists. |

Implement the `promote` CLI command in `cli.py`: parse source and target with `parse_document`, require draft source with at least one source, require `--approval user`, write approved SSOT frontmatter, and append `ssot.update` audit event. Direct SSOT edits remain blocked by Task 6 Hooks.

- [ ] **Step 5: Run the guidance tests and full existing suite.**

Run: `python3 -m unittest discover -s system/tests -v`

Expected: every test written in Tasks 1 through 8 passes.

- [ ] **Step 6: Commit guidance and Skills.**

```bash
git add AGENTS.md wiki/INDEX.md system/policies .agents/skills system/scripts/vault_ops/cli.py system/tests/test_guidance.py
git commit -m "feat: add Codex vault guidance and skills"
```

## Task 9: Pilot Project and End-to-End Verification

**Files:**

- Create: `projects/osdn-system/AGENTS.md`
- Create: `projects/osdn-system/PROJECT.md`
- Create: `projects/osdn-system/.codex/config.toml`
- Create: `projects/osdn-system/notes/project-settings.md`
- Create: `projects/osdn-system/notes/context-ladder.md`
- Create: `projects/osdn-system/sources/design-spec.md`
- Create: `projects/osdn-system/ssot/v1-scope.md`
- Create: `projects/osdn-system/audit/.gitkeep`
- Create: `system/tests/test_e2e.py`

**Interfaces:**

- Consumes all commands and policy files from Tasks 1 through 8.
- Produces a real project capsule named `osdn-system` and executable proof of the primary flows.

- [ ] **Step 1: Write end-to-end tests.**

```python
# system/tests/test_e2e.py
from pathlib import Path
import subprocess
import unittest

REPO = Path(__file__).resolve().parents[2]


class EndToEndTests(unittest.TestCase):
    def run_vault(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["python3", "system/scripts/vault.py", *args], cwd=REPO, text=True, capture_output=True)

    def test_pilot_project_passes_doctor(self) -> None:
        result = self.run_vault("doctor", "--project", "osdn-system")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_project_search_returns_approved_scope_before_wiki(self) -> None:
        result = self.run_vault("search", "--project", "osdn-system", "--scope", "project", "--query", "V1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("projects/osdn-system/ssot/v1-scope.md", result.stdout)
        self.assertNotIn("wiki/", result.stdout)
```

- [ ] **Step 2: Run the end-to-end test and confirm the pilot does not yet exist.**

Run: `python3 -m unittest system.tests.test_e2e -v`

Expected: both tests fail because `osdn-system` is absent.

- [ ] **Step 3: Create the pilot as a real consumer of the system.**

`PROJECT.md` must use `id: osdn-system`, `type: knowledge-system`, `default_search_scope: project`, and list `vault-search`, `note-promote`, and `vault-doctor` as active Skills. Its project `AGENTS.md` must say that only the root system design and this project’s SSOT govern V1 scope. Its config must set `model_reasoning_effort = "high"` and `[tools] web_search = false`.

Create one source note linking to the approved system design, two verified atomic notes, and one approved SSOT `v1-scope.md` whose sources link to both atomic notes. Do not duplicate the full design document in the pilot.

- [ ] **Step 4: Run all automated and Codex-native verification.**

Run: `python3 -m unittest discover -s system/tests -v`

Expected: all unit, integration, policy, Hook, guidance, and end-to-end tests pass.

Run: `python3 system/scripts/vault.py doctor --project osdn-system`

Expected: no `fail` rows.

Run: `./bin/osdn osdn-system --help`

Expected: the launcher completes its quick doctor check, invokes Codex with `-C projects/osdn-system`, and prints Codex help without an unknown setting warning. If Codex asks to trust repository Hooks, inspect and trust only the root Hook command after its source is reviewed.

- [ ] **Step 5: Inspect the final diff and commit the pilot.**

```bash
git diff --check
git status --short
git add projects/osdn-system system/tests/test_e2e.py
git commit -m "test: verify Codex vault pilot"
```

## Final Verification Checklist

- [ ] Run `python3 -m unittest discover -s system/tests -v` and record the number of passing tests.
- [ ] Run `python3 system/scripts/vault.py doctor` and confirm there are no failure diagnostics.
- [ ] Run `git diff --check` and confirm no whitespace errors.
- [ ] Run `git status --short` and confirm only intentional changes remain.
- [ ] Open `AGENTS.md`, a project `AGENTS.md`, `PROJECT.md`, and the project `.codex/config.toml` to confirm each is concise and has one responsibility.
- [ ] In a Codex app task rooted at `projects/osdn-system`, confirm that root and nested guidance load, the project configuration is trusted, and `vault-search` appears in the available Skills list.
- [ ] Ask Codex to update a normal `notes/` file and verify a minimal audit event is appended.
- [ ] Ask Codex to update `ssot/v1-scope.md` directly and verify the Hook blocks it; then use `note-promote` after explicit user approval and verify the SSOT plus audit event are written.
- [ ] Delete `projects/osdn-system/.index/catalog.jsonl`, run a project search, and verify it is rebuilt from Markdown.
