# Codex Research Lab Refresh Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Preserve `projects/naver_screen_agent/` unchanged while turning the rest of the repository into a clean Codex research system with explicit Codex/Antigravity ownership, shared credentials, manual handoff, and repeatable health checks.

**Architecture:** `projects/OWNERS.json` is the only write-ownership registry. Both runtimes may read shared data, credentials, Git history, audits, and caches, while hooks allow writes only inside registered runtime-owned projects and protected approval paths. Codex keeps provisional research and handoff candidates; Claude/Antigravity owns final editing and final SSOT.

**Tech Stack:** Python 3 standard library, JSON, Markdown, TOML configuration, `unittest`, Git.

## Global Constraints

- Keep the existing folder layout and do not add automatic synchronization.
- Never modify any file under `projects/naver_screen_agent/`.
- Delete `projects/instagram/` only after moving its credential values to the ignored root `.env` without printing them.
- Allow each runtime to write only registered owned projects; unregistered projects are no-touch.
- Keep secrets out of output, audits, documents, and Git diffs.
- Preserve current Naver research outside the protected Antigravity project; remove deleted-product and obsolete build artifacts.
- Do not create an implementation commit automatically; the user decides the final checkpoint.

---

### Task 1: Project Ownership Registry

**Files:**
- Create: `projects/OWNERS.json`
- Create: `system/scripts/vault_ops/ownership.py`
- Create: `system/tests/test_ownership.py`
- Modify: `system/scripts/vault_ops/project.py`
- Modify: `system/scripts/vault_ops/cli.py`
- Modify: `system/tests/test_project.py`

**Interfaces:**
- Produces `Ownership(project_id: str, owner: str, other_runtime_policy: str)`.
- Produces `load_owners(vault_root: Path) -> dict[str, Ownership]`.
- Produces `register_owner(vault_root: Path, project_id: str, owner: str) -> Path`.
- Produces `owner_for_target(vault_root: Path, target: Path) -> Ownership | None`.
- Adds CLI `vault.py register <project-id> --owner codex|antigravity`.
- Makes `vault.py new` register every new capsule as `codex`.

- [x] **Step 1: Write failing ownership tests**

```python
def test_loads_antigravity_no_touch_owner(self) -> None:
    owners = load_owners(self.root)
    self.assertEqual(owners["naver_screen_agent"].owner, "antigravity")

def test_new_project_registers_codex_owner(self) -> None:
    create_project(self.root, "alpha", "Alpha", date(2026, 8, 2))
    self.assertEqual(load_owners(self.root)["alpha"].owner, "codex")
```

- [x] **Step 2: Run `python3 -m unittest system.tests.test_ownership system.tests.test_project -v`**

Expected: FAIL because the ownership module and automatic registration do not exist.

- [x] **Step 3: Implement the minimal registry and CLI**

Initial registry:

```json
{
  "version": 1,
  "projects": {
    "naver_screen_agent": {
      "owner": "antigravity",
      "other_runtime_policy": "no-touch"
    }
  }
}
```

Reject malformed JSON, unknown owners, missing `no-touch`, and duplicate registration. Register only after project creation succeeds.

- [x] **Step 4: Re-run the focused tests and expect PASS**

- [x] **Step 5: Run `git diff --check` on Task 1 paths; do not commit**

---

### Task 2: Runtime Write Boundaries and Shared Runtime State

**Files:**
- Modify: `system/scripts/vault_ops/hook_policy.py`
- Modify: `system/scripts/hook.py`
- Modify: `system/scripts/antigravity_hook.py`
- Modify: `system/scripts/vault_ops/audit.py`
- Modify: `system/scripts/vault_ops/indexer.py`
- Modify: `system/tests/test_hooks.py`
- Modify: `system/tests/test_antigravity_hooks.py`
- Modify: `system/tests/test_audit.py`
- Modify: `system/tests/test_search.py`
- Modify: `.gitignore`

**Interfaces:**
- Consumes `owner_for_target()` from Task 1.
- Produces `runtime_write_denial(vault_root: Path, runtime: str, target: Path) -> str | None`.
- Produces runtime/session audit paths under `audit/<runtime>/`.
- Uses `.index/codex/` for Codex cache and reserves `.index/antigravity/` for Antigravity.

- [x] **Step 1: Add failing boundary tests**

```python
def test_codex_denies_patch_to_antigravity_project(self) -> None:
    response = hook.pre_tool_use(self.patch_payload("projects/naver_screen_agent/main.py"))
    self.assertEqual(response["hookSpecificOutput"]["permissionDecision"], "deny")

def test_antigravity_allows_own_project_and_denies_codex_project(self) -> None:
    self.assertEqual(self.pre_file("projects/naver_screen_agent/main.py")["decision"], "ask")
    self.assertEqual(self.pre_file("projects/research/notes/a.md")["decision"], "deny")

def test_runtime_audits_have_distinct_paths(self) -> None:
    codex = audit_path_for(self.root, self.cwd, self.time, "codex", "thread-a")
    antigravity = audit_path_for(self.root, self.cwd, self.time, "antigravity", "run-b")
    self.assertNotEqual(codex, antigravity)
```

- [x] **Step 2: Run focused hook, audit, and search tests**

Run: `python3 -m unittest system.tests.test_hooks system.tests.test_antigravity_hooks system.tests.test_audit system.tests.test_search -v`

Expected: FAIL because runtime ownership and per-runtime state paths are missing.

- [x] **Step 3: Implement owned-write enforcement and runtime state paths**

Both hook adapters use `runtime_write_denial()`. Exact file writes resolve targets. Shell writes mentioning foreign or unregistered project paths are denied. Read-only commands may inspect all workspace paths. Audit destinations are `audit/<runtime>/<YYYY-MM>-<session>.jsonl`; secrets and document bodies stay redacted. Codex catalog tests use `.index/codex/catalog.jsonl`. Add `**/audit/**/*.jsonl`, `.env`, and `**/.env` to `.gitignore`.

- [x] **Step 4: Re-run focused tests and expect PASS**

- [x] **Step 5: Run `git diff --check -- .gitignore system/scripts system/tests`; do not commit**

---

### Task 3: Codex Research and Manual Handoff Workflow

**Files:**
- Delete: `.agents/skills/note-promote/SKILL.md`
- Modify: `.agents/skills/knowledge-ingest/SKILL.md`
- Modify: `.agents/skills/vault-search/SKILL.md`
- Modify: `.agents/rules/osdn-vault.md`
- Modify: `.agents/workflows/knowledge-ingest.md`
- Modify: `AGENTS.md`
- Modify: `README.md`
- Modify: `system/templates/project/PROJECT.md`
- Create: `system/templates/promotion-candidate.md`
- Modify: `system/scripts/vault_ops/cli.py`
- Modify: `system/tests/test_cli_workflows.py`
- Modify: `system/tests/test_guidance.py`

**Interfaces:**
- Removes `vault.py promote` and direct Codex SSOT promotion.
- Produces manual handoff candidates under `outputs/promotion-candidates/`.
- Keeps `search`, `doctor`, `project-check`, `new`, and `register`.

- [x] **Step 1: Add failing manual-handoff tests**

```python
def test_guidance_uses_manual_handoff_not_local_promotion(self) -> None:
    guidance = (REPO / "AGENTS.md").read_text(encoding="utf-8")
    self.assertIn("outputs/promotion-candidates", guidance)
    self.assertNotIn("note-promote", guidance)

def test_promote_command_is_not_registered(self) -> None:
    with self.assertRaises(SystemExit):
        dispatch(Path(tempfile.mkdtemp()), ["promote"])
```

- [x] **Step 2: Run focused CLI and guidance tests**

Run: `python3 -m unittest system.tests.test_cli_workflows system.tests.test_guidance -v`

Expected: FAIL because local SSOT promotion still exists.

- [x] **Step 3: Implement the manual handoff workflow**

The candidate template contains `결론`, `근거`, `한계·금지선`, `출처`, and `Claude 전달 메모`. `knowledge-ingest` keeps originals in `wiki/inbox/drop/`, creates provisional notes, and creates candidates only when requested. Remove the CLI promote branch and direct SSOT write. Keep `ssot/` protected and readable for externally finalized references.

- [x] **Step 4: Re-run focused tests and expect PASS**

- [x] **Step 5: Run `git diff --check` on guidance, templates, CLI, and tests; do not commit**

---

### Task 4: Preserve Shared Credentials and Remove Obsolete Content

**Files:**
- Create locally and keep ignored: `.env`
- Create: `.env.example`
- Delete: `projects/instagram/`
- Delete: `wiki/brand/`
- Delete: `wiki/product/`
- Delete product and brand inputs under `wiki/inbox/drop/`
- Delete: `tmp/`
- Delete: `work/wiki-migration/`
- Delete obsolete Antigravity packages and Realreal assets under `outputs/`
- Delete obsolete LLMWiki, Realreal, Antigravity adapter, and V1 plan/spec documents under `docs/`
- Modify: `wiki/INDEX.md`

**Interfaces:**
- Consumes ignored root `.env` policy from Task 2.
- Preserves remaining `wiki/notes/*naver*` and `outputs/2026-08-02-naver-enterprise-update-deep-research.md`. The user moved needed drop originals before final cleanup on 2026-08-03.
- Preserves without modifying `projects/naver_screen_agent/`.

- [x] **Step 1: Record the protected-project hash and credential key inventory**

Hash every file under `projects/naver_screen_agent/` and record only the combined hash. Confirm without values that `projects/instagram/.env` contains exactly `IG_USER_ID` and `INSTAGRAM_TOKEN`.

- [x] **Step 2: Move credential values without printing them**

Use a local script that reads `projects/instagram/.env`, writes the same key/value lines to root `.env`, applies mode `0600`, and exits without stdout. Create tracked `.env.example` with:

```dotenv
IG_USER_ID=
INSTAGRAM_TOKEN=
```

Verify with `git check-ignore .env` and print only key names.

- [x] **Step 3: Delete exact obsolete paths**

Delete `projects/instagram/`, Realreal Wiki trees and drop files, root `tmp/`, `work/wiki-migration/`, obsolete packaged outputs, and historical documents used only by removed V1, Realreal, LLMWiki migration, or superseded Antigravity package work. Keep the current boundary design and this plan.

- [x] **Step 4: Rewrite the Wiki index for current Naver provisional research**

`wiki/INDEX.md` describes the inbox, provisional notes, manual promotion candidates, and links only to remaining files.

- [x] **Step 5: Verify deletion and preservation**

Run exact `test ! -e` checks for deleted directories, exact `test -f` checks for preserved Naver research, and `git diff --check`. Never print `.env` values.

---

### Task 5: Repeatable Markdown Link Health Check

**Files:**
- Create: `system/scripts/vault_ops/links.py`
- Modify: `system/scripts/vault_ops/cli.py`
- Create: `system/tests/test_links.py`
- Modify: `README.md`

**Interfaces:**
- Produces `check_markdown_links(vault_root: Path, roots: Sequence[Path]) -> list[BrokenLink]`.
- Adds CLI `vault.py links`, returning `1` for missing local Markdown targets and `0` otherwise.
- Excludes `.git/`, `.index/`, dependency/build directories, and Antigravity-owned projects.

- [x] **Step 1: Write failing link-check tests**

```python
def test_reports_missing_relative_markdown_target(self) -> None:
    source = self.write("wiki/INDEX.md", "[missing](notes/missing.md)\n")
    broken = check_markdown_links(self.root, [source.parent])
    self.assertEqual(broken[0].target, "notes/missing.md")

def test_skips_registered_antigravity_project(self) -> None:
    self.write_owners("naver_screen_agent", "antigravity")
    self.write("projects/naver_screen_agent/README.md", "[missing](none.md)\n")
    self.assertEqual(check_markdown_links(self.root, [self.root]), [])
```

- [x] **Step 2: Run `python3 -m unittest system.tests.test_links -v`**

Expected: FAIL because `vault_ops.links` does not exist.

- [x] **Step 3: Implement the checker and CLI**

Ignore HTTP(S), `mailto:`, anchors, image data URLs, and absolute filesystem paths. Resolve URL-decoded relative targets from each source document's parent. Report only source and target paths, never content.

- [x] **Step 4: Run focused and full tests**

Run: `python3 -m unittest system.tests.test_links -v` and `python3 -m unittest discover -s system/tests -v`.

Expected: PASS.

- [x] **Step 5: Run `python3 system/scripts/vault.py links` and expect exit 0**

---

### Task 6: Final Readiness Verification

**Files:**
- Verify all changed paths; do not modify `projects/naver_screen_agent/`.

**Interfaces:**
- Consumes all prior tasks.
- Produces a readiness report with tests, doctor, links, ownership, credentials, deletion, and protected-project evidence.

- [x] **Step 1: Verify protected-project immutability**

Recompute the `projects/naver_screen_agent/` content hash and compare with Task 4 Step 1. If it differs, stop and report without overwriting anything.

- [x] **Step 2: Verify credentials without revealing values**

Confirm root `.env` exists, mode is `0600`, Git ignores it, exactly the expected key names exist, and `git diff` contains neither secret value.

- [x] **Step 3: Run all health checks**

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor
python3 system/scripts/vault.py links
git diff --check
```

- [x] **Step 4: Verify active references and ownership**

Confirm no active file outside the current design and plan mentions deleted project paths or `inbox/raw/`. Parse `projects/OWNERS.json` with `python3 -m json.tool` and confirm `naver_screen_agent` is Antigravity-owned.

- [x] **Step 5: Report without committing**

Report removed categories, preserved files, test count, doctor and link results, protected-project hash comparison, and any unrelated user changes. Leave final staging and commit to the user.
