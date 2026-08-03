# Clean Git Checkpoint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build ownership-derived automatic checkpoint exclusion and create a new local `codex/research-lab-refresh` branch with one clean Research Lab checkpoint commit on top of `main`.

**Architecture:** `projects/OWNERS.json` is the only source of project write ownership. A new checkpoint-scope module derives foreign projects, validates staged changes, and stages Codex changes with dynamic Git exclusion pathspecs. The current branch remains a recovery source; its final tree is squash-merged into a new branch so obsolete intermediate history is not inherited.

**Tech Stack:** Python 3 standard library, Git CLI, JSON, `unittest`.

## Global Constraints

- Never modify, stage, or commit a file owned by Antigravity.
- Derive every project exclusion from `projects/OWNERS.json`; do not hard-code `naver_screen_agent` in checkpoint logic.
- Treat every existing unregistered project directory as no-touch and abort before staging.
- Allow a deleted, absent, unregistered legacy project only as a staged deletion during this one-time cleanup.
- Keep root `.env`, nested `.env`, audit JSONL, `.index/`, `.superpowers/`, `.worktrees/`, and `backups/` out of Git.
- Keep `main`, the remote, and `codex/realreal-core-ssot` unchanged except for normal new commits on the recovery branch.
- Do not push, merge into `main`, force-push, rebase, reset, or delete a branch.
- The final clean branch must have exactly one commit beyond `main`.

---

### Task 1: Ownership-Derived Checkpoint Scope

**Files:**
- Create: `system/scripts/vault_ops/checkpoint_scope.py`
- Create: `system/tests/test_checkpoint_scope.py`

**Interfaces:**
- Consumes: `load_owners(vault_root: Path) -> dict[str, Ownership]` from `vault_ops.ownership`.
- Produces: `StagedChange(status: str, paths: tuple[PurePosixPath, ...])`.
- Produces: `checkpoint_excluded_projects(vault_root: Path, runtime: str) -> tuple[str, ...]`.
- Produces: `unregistered_project_directories(vault_root: Path) -> tuple[str, ...]`.
- Produces: `validate_checkpoint_changes(vault_root: Path, runtime: str, changes: Sequence[StagedChange]) -> tuple[str, ...]`.

- [ ] **Step 1: Write failing pure scope tests**

Create `system/tests/test_checkpoint_scope.py` with temporary vault helpers and these cases:

```python
from pathlib import Path, PurePosixPath
import json
import tempfile
import unittest

from system.scripts.vault_ops.checkpoint_scope import (
    StagedChange,
    checkpoint_excluded_projects,
    unregistered_project_directories,
    validate_checkpoint_changes,
)


class CheckpointScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        (self.root / "projects" / "codex-lab").mkdir(parents=True)
        (self.root / "projects" / "antigravity-app").mkdir()
        (self.root / "projects" / "OWNERS.json").write_text(
            json.dumps({
                "version": 1,
                "projects": {
                    "codex-lab": {"owner": "codex", "other_runtime_policy": "no-touch"},
                    "antigravity-app": {"owner": "antigravity", "other_runtime_policy": "no-touch"},
                },
            }),
            encoding="utf-8",
        )

    def test_codex_excludes_every_antigravity_owner(self) -> None:
        self.assertEqual(
            checkpoint_excluded_projects(self.root, "codex"),
            ("antigravity-app",),
        )

    def test_new_antigravity_owner_is_excluded_without_code_change(self) -> None:
        data = json.loads((self.root / "projects" / "OWNERS.json").read_text())
        data["projects"]["future-app"] = {
            "owner": "antigravity",
            "other_runtime_policy": "no-touch",
        }
        (self.root / "projects" / "OWNERS.json").write_text(json.dumps(data))
        self.assertEqual(
            checkpoint_excluded_projects(self.root, "codex"),
            ("antigravity-app", "future-app"),
        )

    def test_existing_unregistered_project_blocks_staging(self) -> None:
        (self.root / "projects" / "unknown-app").mkdir()
        self.assertEqual(
            unregistered_project_directories(self.root),
            ("unknown-app",),
        )

    def test_foreign_owned_staged_path_is_rejected(self) -> None:
        changes = (StagedChange("M", (PurePosixPath("projects/antigravity-app/main.py"),)),)
        errors = validate_checkpoint_changes(self.root, "codex", changes)
        self.assertIn("project is antigravity-owned: antigravity-app", errors)

    def test_absent_unregistered_legacy_deletion_is_allowed(self) -> None:
        changes = (StagedChange("D", (PurePosixPath("projects/retired/README.md"),)),)
        self.assertEqual(validate_checkpoint_changes(self.root, "codex", changes), ())

    def test_antigravity_rejects_shared_root_change(self) -> None:
        changes = (StagedChange("M", (PurePosixPath("README.md"),)),)
        errors = validate_checkpoint_changes(self.root, "antigravity", changes)
        self.assertIn("shared root governance is codex-owned: README.md", errors)
```

- [ ] **Step 2: Run the scope tests and verify RED**

Run:

```sh
python3 -m unittest system.tests.test_checkpoint_scope -v
```

Expected: import failure because `vault_ops.checkpoint_scope` does not exist.

- [ ] **Step 3: Implement the immutable scope model**

Create `checkpoint_scope.py` with:

```python
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Sequence

from .ownership import load_owners


RUNTIMES = {"codex", "antigravity"}


@dataclass(frozen=True)
class StagedChange:
    status: str
    paths: tuple[PurePosixPath, ...]


def _runtime(runtime: str) -> str:
    if runtime not in RUNTIMES:
        raise ValueError("runtime must be codex or antigravity")
    return runtime


def checkpoint_excluded_projects(vault_root: Path, runtime: str) -> tuple[str, ...]:
    runtime = _runtime(runtime)
    return tuple(sorted(
        project_id
        for project_id, ownership in load_owners(vault_root).items()
        if ownership.owner != runtime
    ))


def unregistered_project_directories(vault_root: Path) -> tuple[str, ...]:
    owners = load_owners(vault_root)
    projects = vault_root / "projects"
    return tuple(sorted(
        path.name
        for path in projects.iterdir()
        if path.is_dir() and path.name not in owners
    ))
```

Implement `validate_checkpoint_changes()` with these exact rules:

- Root/shared paths are allowed only for `codex`.
- `projects/OWNERS.json` is allowed only for `codex`.
- A registered same-runtime project path is allowed.
- A registered other-runtime project path returns `project is OWNER-owned: PROJECT_ID`.
- An unregistered project change is allowed only when every change status is `D` and the project directory does not exist.
- All other unregistered project changes return `unregistered project is no-touch: PROJECT_ID`.
- Validate every path in a rename/copy change, not only the destination.

- [ ] **Step 4: Run the scope tests and verify GREEN**

Run:

```sh
python3 -m unittest system.tests.test_checkpoint_scope -v
```

Expected: all tests pass.

- [ ] **Step 5: Run focused regression tests and commit**

Run:

```sh
python3 -m unittest system.tests.test_ownership system.tests.test_hooks system.tests.test_antigravity_hooks -v
git diff --check -- system/scripts/vault_ops/checkpoint_scope.py system/tests/test_checkpoint_scope.py
```

Commit only Task 1 paths:

```sh
git add system/scripts/vault_ops/checkpoint_scope.py system/tests/test_checkpoint_scope.py
git commit -m "feat(system): derive checkpoint scope from ownership"
```

---

### Task 2: Safe Automatic Staging and Cached-Diff Validation

**Files:**
- Modify: `system/scripts/vault_ops/checkpoint_scope.py`
- Modify: `system/tests/test_checkpoint_scope.py`

**Interfaces:**
- Consumes: Task 1 scope and validation functions.
- Produces: `read_staged_changes(vault_root: Path) -> tuple[StagedChange, ...]`.
- Produces: `stage_checkpoint(vault_root: Path, runtime: str, project_id: str | None = None) -> tuple[StagedChange, ...]`.

- [ ] **Step 1: Add failing real-Git integration tests**

Extend the test file with a helper that initializes a temporary repository and commits a baseline:

```python
import subprocess


def git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "core.fsmonitor=false", *arguments],
        cwd=root,
        text=True,
        capture_output=True,
        check=True,
    )
```

Add this complete method to `CheckpointScopeTests`:

```python
def git_vault(self) -> Path:
    root = Path(tempfile.mkdtemp())
    git(root, "init")
    git(root, "config", "user.name", "OSDN Test")
    git(root, "config", "user.email", "osdn-test@example.invalid")
    (root / "projects" / "codex-lab").mkdir(parents=True)
    (root / "projects" / "antigravity-app").mkdir()
    (root / "projects" / "OWNERS.json").write_text(
        json.dumps({
            "version": 1,
            "projects": {
                "codex-lab": {
                    "owner": "codex",
                    "other_runtime_policy": "no-touch",
                },
                "antigravity-app": {
                    "owner": "antigravity",
                    "other_runtime_policy": "no-touch",
                },
            },
        }),
        encoding="utf-8",
    )
    (root / "README.md").write_text("baseline\n", encoding="utf-8")
    (root / "projects" / "codex-lab" / "main.py").write_text(
        "baseline\n", encoding="utf-8"
    )
    (root / "projects" / "antigravity-app" / "main.py").write_text(
        "baseline\n", encoding="utf-8"
    )
    git(root, "add", ".")
    git(root, "commit", "-m", "baseline")
    return root
```

Add these cases:

```python
def test_codex_stage_excludes_all_antigravity_projects(self) -> None:
    root = self.git_vault()
    (root / "README.md").write_text("changed\n")
    (root / "projects" / "codex-lab" / "main.py").write_text("changed\n")
    (root / "projects" / "antigravity-app" / "main.py").write_text("changed\n")

    changes = stage_checkpoint(root, "codex")
    names = {path.as_posix() for change in changes for path in change.paths}

    self.assertIn("README.md", names)
    self.assertIn("projects/codex-lab/main.py", names)
    self.assertNotIn("projects/antigravity-app/main.py", names)

def test_stage_aborts_before_git_add_for_unregistered_directory(self) -> None:
    root = self.git_vault()
    (root / "projects" / "unknown-app").mkdir()
    with self.assertRaisesRegex(ValueError, "unregistered project"):
        stage_checkpoint(root, "codex")
    self.assertEqual(read_staged_changes(root), ())

def test_antigravity_stage_requires_owned_project(self) -> None:
    root = self.git_vault()
    with self.assertRaisesRegex(ValueError, "project is codex-owned"):
        stage_checkpoint(root, "antigravity", "codex-lab")
```

- [ ] **Step 2: Run the integration tests and verify RED**

Run:

```sh
python3 -m unittest system.tests.test_checkpoint_scope -v
```

Expected: failures because `stage_checkpoint` and `read_staged_changes` do not exist.

- [ ] **Step 3: Parse staged changes safely**

Implement `read_staged_changes()` using:

```python
subprocess.run(
    ["git", "-c", "core.fsmonitor=false", "diff", "--cached", "--name-status", "-z"],
    cwd=vault_root,
    capture_output=True,
    check=True,
)
```

Parse one path for normal status codes and two paths for `R` and `C` status codes. Decode with UTF-8 and `surrogateescape`. Preserve every old/new path in `StagedChange.paths`.

- [ ] **Step 4: Implement automatic stage exclusion**

Implement `stage_checkpoint()` with this sequence:

1. Reject a non-empty index with `ValueError("checkpoint staging requires an empty index")`.
2. Reject any `unregistered_project_directories()` result before invoking `git add`.
3. For `codex`, run one subprocess argument list equivalent to:

```python
excluded = checkpoint_excluded_projects(vault_root, "codex")
arguments = [
    "git", "-c", "core.fsmonitor=false", "add", "-A", "--", ".",
    *(f":(exclude)projects/{project_id}/**" for project_id in excluded),
]
```

4. For `antigravity`, require `project_id`, verify its registry owner is Antigravity, and stage only `projects/PROJECT_ID`.
5. Read staged changes and call `validate_checkpoint_changes()`.
6. Raise `ValueError("; ".join(errors))` for validation errors; never print file content.
7. Return the validated staged changes.

- [ ] **Step 5: Run focused tests and commit**

Run:

```sh
python3 -m unittest system.tests.test_checkpoint_scope -v
python3 -m unittest system.tests.test_ownership system.tests.test_checkpoint_scope -v
git diff --check -- system/scripts/vault_ops/checkpoint_scope.py system/tests/test_checkpoint_scope.py
```

Commit only Task 2 paths:

```sh
git add system/scripts/vault_ops/checkpoint_scope.py system/tests/test_checkpoint_scope.py
git commit -m "feat(system): stage checkpoints by project ownership"
```

---

### Task 3: Checkpoint CLI, Hook Classification, and Guidance

**Files:**
- Modify: `system/scripts/vault_ops/cli.py`
- Modify: `system/scripts/vault_ops/hook_policy.py`
- Modify: `system/tests/test_cli_workflows.py`
- Modify: `system/tests/test_hooks.py`
- Modify: `README.md`
- Modify: `AGENTS.md`
- Modify: `.agents/workflows/checkpoint.md`

**Interfaces:**
- Consumes: `stage_checkpoint()` and `read_staged_changes()` from Task 2.
- Adds CLI: `vault.py checkpoint-stage --runtime codex|antigravity [--project PROJECT_ID]`.
- Adds CLI: `vault.py checkpoint-check --runtime codex|antigravity`.

- [ ] **Step 1: Add failing CLI and policy tests**

Add a CLI test that creates a real temporary Git vault, registers Codex and Antigravity projects, modifies both, then verifies:

```python
result = dispatch(root, ["checkpoint-stage", "--runtime", "codex"])
self.assertEqual(result, 0)
staged = git(root, "diff", "--cached", "--name-only").stdout.splitlines()
self.assertIn("README.md", staged)
self.assertNotIn("projects/antigravity-app/main.py", staged)
self.assertEqual(dispatch(root, ["checkpoint-check", "--runtime", "codex"]), 0)
```

In `test_cli_workflows.py`, keep the helper local to the test module rather than importing test code:

```python
from pathlib import Path
import json
import subprocess
import tempfile


def git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "core.fsmonitor=false", *arguments],
        cwd=root,
        text=True,
        capture_output=True,
        check=True,
    )


def git_vault() -> Path:
    root = Path(tempfile.mkdtemp())
    git(root, "init")
    git(root, "config", "user.name", "OSDN Test")
    git(root, "config", "user.email", "osdn-test@example.invalid")
    (root / "projects" / "codex-lab").mkdir(parents=True)
    (root / "projects" / "antigravity-app").mkdir()
    (root / "projects" / "OWNERS.json").write_text(
        json.dumps({
            "version": 1,
            "projects": {
                "codex-lab": {
                    "owner": "codex",
                    "other_runtime_policy": "no-touch",
                },
                "antigravity-app": {
                    "owner": "antigravity",
                    "other_runtime_policy": "no-touch",
                },
            },
        }),
        encoding="utf-8",
    )
    (root / "README.md").write_text("baseline\n", encoding="utf-8")
    (root / "projects" / "codex-lab" / "main.py").write_text(
        "baseline\n", encoding="utf-8"
    )
    (root / "projects" / "antigravity-app" / "main.py").write_text(
        "baseline\n", encoding="utf-8"
    )
    git(root, "add", ".")
    git(root, "commit", "-m", "baseline")
    return root
```

Add policy assertions:

```python
self.assertTrue(command_is_write(
    "python3 system/scripts/vault.py checkpoint-stage --runtime codex"
))
self.assertTrue(command_is_read_only(
    "python3 system/scripts/vault.py checkpoint-check --runtime codex"
))
```

- [ ] **Step 2: Run focused tests and verify RED**

Run:

```sh
python3 -m unittest system.tests.test_cli_workflows system.tests.test_hooks -v
```

Expected: parser or assertion failures because checkpoint commands are not registered.

- [ ] **Step 3: Add deterministic CLI behavior**

In `cli.py`:

- Register both parsers with `--runtime` choices `codex` and `antigravity`.
- Add optional `--project` only to `checkpoint-stage`.
- `checkpoint-stage` calls `stage_checkpoint()` and prints only `staged\tCOUNT`.
- `checkpoint-check` calls `read_staged_changes()` then `validate_checkpoint_changes()`; raise `ValueError` for errors and print only `checked\tCOUNT` on success.
- Never print file content, command output, environment values, or diff bodies.

In `hook_policy.py`:

- Classify `checkpoint-stage` as a vault write command.
- Classify `checkpoint-check` as read-only.
- Keep Antigravity root-governance restrictions enforced by the adapter and CLI validation.

- [ ] **Step 4: Update operating guidance**

Document this exact Codex checkpoint sequence in `README.md`, `AGENTS.md`, and `.agents/workflows/checkpoint.md`:

```sh
python3 system/scripts/vault.py checkpoint-stage --runtime codex
python3 system/scripts/vault.py checkpoint-check --runtime codex
git diff --cached --name-status
```

State that new Antigravity projects become automatically excluded after `vault.py register PROJECT_ID --owner antigravity`, and that an unregistered project blocks staging.

- [ ] **Step 5: Run focused and full tests, then commit**

Run:

```sh
python3 -m unittest system.tests.test_cli_workflows system.tests.test_hooks system.tests.test_antigravity_hooks -v
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor
python3 system/scripts/vault.py links
git diff --check
```

Commit only Task 3 paths:

```sh
git add system/scripts/vault_ops/cli.py system/scripts/vault_ops/hook_policy.py system/tests/test_cli_workflows.py system/tests/test_hooks.py README.md AGENTS.md .agents/workflows/checkpoint.md
git commit -m "docs(system): automate ownership-safe checkpoints"
```

---

### Task 4: Recovery-Branch Final Checkpoint

**Files:**
- Stage all intended remaining Codex-system changes.
- Exclude all ignored local state and every Antigravity-owned project.

**Interfaces:**
- Consumes: `vault.py checkpoint-stage` and `vault.py checkpoint-check`.
- Produces: a committed final recovery tree on `codex/realreal-core-ssot`.

- [ ] **Step 1: Record immutable preflight evidence**

Run and record only the resulting hash, mode, key names, branch OIDs, and exit codes:

```sh
find projects/naver_screen_agent -type f -print0 | sort -z | xargs -0 shasum -a 256 | shasum -a 256
stat -f '%Lp' .env
git check-ignore -q .env
awk -F= '!/^[[:space:]]*#/ && NF {print $1}' .env | sort
git rev-parse main
git rev-parse codex/realreal-core-ssot
git show-ref --verify --quiet refs/heads/codex/research-lab-refresh
```

Expected: protected hash equals `1da5046aa03c0757622c031e37a601c01110a9b144c9fc36817318eab9693495`, mode is `600`, `.env` is ignored, and the clean branch does not yet exist.

- [ ] **Step 2: Run all pre-checkpoint health checks**

Run:

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor
python3 system/scripts/vault.py links
git diff --check
git diff --cached --quiet
```

Expected: all return zero and the index is empty.

- [ ] **Step 3: Stage automatically and inspect scope**

Run:

```sh
python3 system/scripts/vault.py checkpoint-stage --runtime codex
python3 system/scripts/vault.py checkpoint-check --runtime codex
git diff --cached --name-status
git diff --cached --name-only -- projects/naver_screen_agent
```

Expected: the first three commands succeed; the final command prints nothing.

Verify no forbidden staged path:

```sh
git diff --cached --name-only | rg '(^|/)(\.env|audit/.*\.jsonl|\.index/|\.superpowers/|\.worktrees/|backups/)'
```

Expected: no output and `rg` exit 1.

- [ ] **Step 4: Verify staged secrets without revealing values**

Run:

```sh
python3 -c 'from pathlib import Path; import subprocess; lines=[line for line in Path(".env").read_text().splitlines() if line and not line.lstrip().startswith("#")]; values=[line.split("=",1)[1] for line in lines if "=" in line and line.split("=",1)[1]]; diff=subprocess.run(["git","-c","core.fsmonitor=false","diff","--cached","--no-ext-diff"],capture_output=True,check=True).stdout; assert all(value.encode() not in diff for value in values); print("SECRET_DIFF_MATCHES=0")'
```

Expected: `SECRET_DIFF_MATCHES=0` and exit 0.

- [ ] **Step 5: Commit the recovery checkpoint**

Commit all validated staged changes:

```sh
git commit -m "chore(system): checkpoint research lab refresh"
```

Re-run `git status --short`; expected visible untracked state is only `?? projects/naver_screen_agent/`.

---

### Task 5: Create the Single-Commit Clean Branch

**Files:**
- No new source files; Git branch and index operation only.

**Interfaces:**
- Consumes: the committed final tree on `codex/realreal-core-ssot`.
- Produces: `codex/research-lab-refresh` with exactly one commit beyond `main`.

- [ ] **Step 1: Confirm safe switch conditions**

Run:

```sh
git diff --quiet
git diff --cached --quiet
git show-ref --verify --quiet refs/heads/codex/research-lab-refresh
```

Expected: both diffs are clean and the branch lookup exits 1. `projects/naver_screen_agent/` may remain visible as untracked.

- [ ] **Step 2: Create the clean branch from local main**

Run:

```sh
git switch -c codex/research-lab-refresh main
git merge --squash codex/realreal-core-ssot
```

Do not pull, push, rebase, reset, or delete any branch.

- [ ] **Step 3: Validate the squash index**

Run:

```sh
python3 system/scripts/vault.py checkpoint-check --runtime codex
git diff --cached --name-status
git diff --cached --name-only -- projects/naver_screen_agent
```

Expected: validation succeeds and the protected-project query prints nothing.

Verify the staged tree matches the recovery branch:

```sh
git diff --cached --quiet codex/realreal-core-ssot
```

Expected: exit 0.

- [ ] **Step 4: Re-run staged secret and protected hash checks**

Run:

```sh
python3 -c 'from pathlib import Path; import subprocess; lines=[line for line in Path(".env").read_text().splitlines() if line and not line.lstrip().startswith("#")]; values=[line.split("=",1)[1] for line in lines if "=" in line and line.split("=",1)[1]]; diff=subprocess.run(["git","-c","core.fsmonitor=false","diff","--cached","--no-ext-diff"],capture_output=True,check=True).stdout; assert all(value.encode() not in diff for value in values); print("SECRET_DIFF_MATCHES=0")'
find projects/naver_screen_agent -type f -print0 | sort -z | xargs -0 shasum -a 256 | shasum -a 256
```

Expected: `SECRET_DIFF_MATCHES=0`; the hash remains `1da5046aa03c0757622c031e37a601c01110a9b144c9fc36817318eab9693495`.

- [ ] **Step 5: Create the clean checkpoint commit**

Run:

```sh
git commit -m "chore(system): initialize Codex research lab"
```

Do not push or merge into `main`.

---

### Task 6: Final Branch and Runtime Verification

**Files:**
- Verify only; no source changes.

**Interfaces:**
- Produces: final readiness and Git-history report.

- [ ] **Step 1: Prove the clean history shape**

Run:

```sh
git branch --show-current
git rev-list --count main..HEAD
git log --oneline main..HEAD
git show-ref --verify refs/heads/codex/realreal-core-ssot
```

Expected: current branch is `codex/research-lab-refresh`, count is `1`, one checkpoint commit is listed, and the recovery branch still exists.

- [ ] **Step 2: Prove final-tree equivalence and project exclusion**

Run:

```sh
git diff --exit-code codex/realreal-core-ssot..HEAD
git diff --name-only main..HEAD -- projects/naver_screen_agent
git ls-files -- projects/naver_screen_agent
```

Expected: every command prints nothing and returns zero. The untracked Antigravity project remains on disk but is not in the Codex commit.

- [ ] **Step 3: Re-run full runtime health checks**

Run:

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor
python3 system/scripts/vault.py links
git diff --check main..HEAD
```

Expected: all tests pass and every command returns zero.

- [ ] **Step 4: Verify credentials and protected project**

Run without printing secret values:

```sh
stat -f '%Lp' .env
git check-ignore -q .env
awk -F= '!/^[[:space:]]*#/ && NF {print $1}' .env | sort
python3 -c 'from pathlib import Path; import subprocess; lines=[line for line in Path(".env").read_text().splitlines() if line and not line.lstrip().startswith("#")]; keys=sorted(line.split("=",1)[0] for line in lines if "=" in line); assert keys == ["IG_USER_ID", "INSTAGRAM_TOKEN"]; values=[line.split("=",1)[1] for line in lines if "=" in line and line.split("=",1)[1]]; diff=subprocess.run(["git","-c","core.fsmonitor=false","diff","--no-ext-diff","main..HEAD"],capture_output=True,check=True).stdout; assert all(value.encode() not in diff for value in values); print("SECRET_DIFF_MATCHES=0")'
find projects/naver_screen_agent -type f -print0 | sort -z | xargs -0 shasum -a 256 | shasum -a 256
```

Expected: mode `600`, the two expected key names, `SECRET_DIFF_MATCHES=0`, and protected hash `1da5046aa03c0757622c031e37a601c01110a9b144c9fc36817318eab9693495`.

- [ ] **Step 5: Report and stop before integration**

Report:

- Final branch name and one-commit history.
- Recovery branch preservation.
- Automatic exclusion behavior for future Antigravity projects.
- Test count, Doctor, link, diff, secret, and protected-hash results.
- Expected remaining untracked `projects/naver_screen_agent/` state.

Do not merge into `main`, push, delete the recovery branch, or stage the Antigravity project.
