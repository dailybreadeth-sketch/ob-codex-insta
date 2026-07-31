# LLMwiki Ingestion and Atomic Notes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a deterministic Codex-operated pipeline that scans one shared inbox, preserves source identity, extracts supported documents, creates or enriches validated global and project atomic notes, reports uncertainty and conflicts, and keeps all SSOT writes approval-gated.

**Architecture:** Python standard-library modules own fingerprinting, extraction adapters, controlled schemas, proposal validation, transactional Markdown writes, reports, audit events, search ranking, and diagnostics. A `knowledge-ingest` Skill uses Codex as the LLM reasoning layer: it reads prepared source packets, searches existing notes, and writes a constrained proposal JSON that deterministic code validates and applies. Poppler `pdftotext` is the only optional external runtime dependency; its absence produces a diagnostic and quarantined source record rather than a partial note.

**Tech Stack:** Python 3.11+ standard library, Poppler `pdftotext` for PDF text extraction, Markdown, controlled YAML frontmatter, JSON/JSONL, `unittest`, Codex Skills, Git.

## Global Constraints

- V1 inputs are Markdown, TXT, PDF, DOCX, and local HTML web documents.
- Do not add an SDK, hosted database, vector store, package manager, background server, or file watcher.
- Original files under `inbox/raw/` are read-only and must remain byte-identical.
- All durable note filenames use `<type>--<english-kebab-topic>.md`.
- Atomic note titles and bodies default to Korean; filenames remain English kebab-case.
- Atomic note types are exactly `concept`, `claim`, `decision`, `procedure`, and `entity`.
- Atomic note statuses are exactly `draft`, `verified`, `disputed`, and `archived`.
- Atomic scopes are exactly `global` or `project:<existing-project-id>`.
- LLM output never writes Markdown directly; it writes proposal JSON and deterministic code validates and applies it.
- Every proposed claim must carry at least one exact evidence excerpt found in its extracted source text.
- Automatic updates may add sources, tags, related links, conditions, and clarifying prose only when the core meaning is unchanged.
- Meaning-changing edits, scope ambiguity, and conflicts go to review output rather than overwriting knowledge.
- No command in this plan may create or modify SSOT without an explicit `--approval user` argument obtained after showing source, target, and diff.
- `AGENTS.md`, `system/`, `.codex/`, and SSOT changes require explicit user approval immediately before the first protected write.
- Audit events contain IDs, paths, decisions, and validation summaries only; never full source text, full note bodies, long output, conversations, or secrets.
- Every task uses red-green TDD and ends with `vault-doctor`, relevant tests, and a focused commit.

---

## File Map

| File or directory | Responsibility |
|---|---|
| `inbox/raw/.gitkeep` | Single shared drop location; originals remain untouched. |
| `inbox/quarantine/.gitkeep` | Short diagnostic stubs for unreadable sources; originals stay in `raw/`. |
| `sources/.gitkeep` | Durable source metadata documents keyed by content hash. |
| `wiki/notes/.gitkeep` | Global atomic notes. |
| `wiki/ssot/.gitkeep` | Approved global SSOT. |
| `system/scripts/vault_ops/naming.py` | Atomic note type, scope, filename, topic, and target-path validation. |
| `system/scripts/vault_ops/extractors.py` | Read-only extraction adapters for Markdown, TXT, HTML, DOCX, and PDF. |
| `system/scripts/vault_ops/ingestion.py` | Inbox scanning, fingerprints, source records, run packets, and run ledger. |
| `system/scripts/vault_ops/proposals.py` | Proposal JSON parsing, type validation, evidence verification, and operation validation. |
| `system/scripts/vault_ops/note_writer.py` | Render atomic notes and apply a validated batch with rollback. |
| `system/scripts/vault_ops/reporting.py` | Review queue, conflict, failure, SSOT-candidate, and batch summary Markdown. |
| `system/scripts/vault_ops/metadata.py` | Parse the expanded atomic-note metadata while retaining legacy note compatibility. |
| `system/scripts/vault_ops/cli.py` | `ingest prepare`, `ingest apply`, search order, and global promotion command dispatch. |
| `system/scripts/vault_ops/search.py` | Project SSOT → global SSOT → project notes → global notes ranking. |
| `system/scripts/vault_ops/doctor.py` | Shared-ingestion structure, schemas, source links, and PDF extractor diagnostics. |
| `system/templates/note.md` | Canonical atomic-note template. |
| `system/templates/source.md` | Canonical source metadata template. |
| `.agents/skills/knowledge-ingest/SKILL.md` | Codex reasoning loop from prepared source packet to validated proposal and report. |
| `.agents/skills/note-promote/SKILL.md` | Approval workflow for both project and global SSOT. |
| `system/tests/fixtures/ingestion/` | Small deterministic fixture documents for every supported adapter. |
| `system/tests/test_naming.py` | Filename and scope rules. |
| `system/tests/test_extractors.py` | Format adapters and failure behavior. |
| `system/tests/test_ingestion.py` | Scanning, hashing, ledger, revisions, and idempotency. |
| `system/tests/test_proposals.py` | Proposal schema, evidence, operation, and protected-target checks. |
| `system/tests/test_note_writer.py` | Create, enrich, rollback, and conflict behavior. |
| `system/tests/test_reporting.py` | Concise review and run reports. |
| `system/tests/test_ingestion_cli.py` | Prepare/apply command integration and repeated-run behavior. |

## Stable Interfaces

| Module | Interface |
|---|---|
| `naming.py` | `validate_atomic_filename(name: str) -> None`; `validate_scope(vault_root: Path, scope: str) -> None`; `resolve_note_target(vault_root: Path, scope: str, filename: str) -> Path` |
| `extractors.py` | `ExtractionResult(text: str, extractor: str, version: str)`; `extract_text(path: Path, pdf_command: str = "pdftotext") -> ExtractionResult` |
| `ingestion.py` | `SourcePacket(source_id: str, source_path: str, sha256: str, media_type: str, extraction_path: str, extractor: str, extractor_version: str)`; `prepare_run(vault_root: Path, run_id: str, pdf_command: str = "pdftotext") -> RunManifest`; `mark_run_applied(vault_root: Path, run_id: str, source_ids: tuple[str, ...]) -> None` |
| `proposals.py` | `Evidence(source_id: str, excerpt: str)`; `NoteProposal(operation: str, target: str | None, note_type: str, scope: str, title: str, topic: str, tags: tuple[str, ...], related: tuple[str, ...], confidence: str, body: str | None, conditions: tuple[str, ...], clarifications: tuple[str, ...], evidence: tuple[Evidence, ...])`; `load_and_validate_proposals(vault_root: Path, manifest_path: Path, proposal_path: Path) -> ProposalBatch` |
| `note_writer.py` | `render_atomic_note(proposal: NoteProposal, note_id: str, today: date) -> str`; `apply_proposal_batch(vault_root: Path, batch: ProposalBatch, today: date | None = None) -> ApplyResult`; `finalize_apply_result(vault_root: Path, result: ApplyResult) -> None`; `rollback_apply_result(vault_root: Path, result: ApplyResult) -> None` |
| `reporting.py` | `write_run_reports(vault_root: Path, manifest: RunManifest, result: ApplyResult) -> tuple[Path, ...]` |

---

### Task 1: Atomic Metadata and Naming Contract

**Files:**

- Create: `system/scripts/vault_ops/naming.py`
- Create: `system/tests/test_naming.py`
- Modify: `system/scripts/vault_ops/metadata.py`
- Modify: `system/tests/test_metadata.py`
- Modify: `system/templates/note.md`

**Interfaces:**

- Consumes: Existing `parse_frontmatter`, `_string`, `_string_tuple`, and `parse_document` behavior.
- Produces: Expanded `Document` fields and the three `naming.py` interfaces from the Stable Interfaces table.

- [ ] **Step 1: Obtain approval for protected writes**

Show every protected path the full plan may modify—`AGENTS.md`, `system/scripts/`, `system/templates/`, `system/policies/`, `system/tests/`, and the prior system design—and request permission because `system/` and `AGENTS.md` are protected. Do not modify a protected file until the user approves the displayed scope.

- [ ] **Step 2: Write failing naming and metadata tests**

Add tests with these cases:

```python
def test_accepts_atomic_kebab_filename(self) -> None:
    validate_atomic_filename("claim--project-ssot-precedence.md")

def test_rejects_invalid_atomic_filenames(self) -> None:
    for name in ("Claim--x.md", "claim_project.md", "note.md", "claim--한글.md"):
        with self.subTest(name=name), self.assertRaises(ValueError):
            validate_atomic_filename(name)

def test_resolves_global_and_project_targets(self) -> None:
    root = self.make_vault()
    self.assertEqual(
        resolve_note_target(root, "global", "concept--atomic-note.md"),
        root / "wiki/notes/concept--atomic-note.md",
    )
    self.assertEqual(
        resolve_note_target(root, "project:alpha", "claim--customer-need.md"),
        root / "projects/alpha/notes/claim--customer-need.md",
    )
```

Extend `test_metadata.py` with a complete atomic note asserting `id`, `scope`, `related`, `confidence`, and `created`, plus rejection tests for an atomic note with no source, an unknown status, or an invalid scope.

- [ ] **Step 3: Run tests and verify the red state**

Run:

```bash
python3 -m unittest system.tests.test_naming system.tests.test_metadata -v
```

Expected: import failure for `vault_ops.naming` and missing atomic fields in `Document`.

- [ ] **Step 4: Implement the naming and metadata contract**

Use these exact constants and path rules:

```python
ATOMIC_TYPES = frozenset({"concept", "claim", "decision", "procedure", "entity"})
ATOMIC_STATUSES = frozenset({"draft", "verified", "disputed", "archived"})
ATOMIC_NAME = re.compile(
    r"^(concept|claim|decision|procedure|entity)--[a-z0-9]+(?:-[a-z0-9]+)*(?:--[a-f0-9]{8})?\.md$"
)

def resolve_note_target(vault_root: Path, scope: str, filename: str) -> Path:
    validate_atomic_filename(filename)
    if scope == "global":
        return vault_root / "wiki" / "notes" / filename
    validate_scope(vault_root, scope)
    project_id = scope.removeprefix("project:")
    return vault_root / "projects" / project_id / "notes" / filename
```

Retain legacy `type: note` parsing. Apply the expanded required fields only when `doc_type` belongs to `ATOMIC_TYPES`, so existing V1 notes remain readable during migration.

- [ ] **Step 5: Update the atomic-note template**

Set the template keys in this order: `id`, `type`, `status`, `scope`, `title`, `tags`, `sources`, `related`, `confidence`, `created`, `updated`. Keep one H1 below frontmatter.

- [ ] **Step 6: Run Task 1 verification**

```bash
python3 -m unittest system.tests.test_naming system.tests.test_metadata -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass and doctor exits 0.

- [ ] **Step 7: Commit Task 1**

```bash
git add system/scripts/vault_ops/naming.py system/scripts/vault_ops/metadata.py system/tests/test_naming.py system/tests/test_metadata.py system/templates/note.md
git commit -m "feat(vault): define atomic note contract"
```

---

### Task 2: Read-Only Document Extractors

**Files:**

- Create: `system/scripts/vault_ops/extractors.py`
- Create: `system/tests/test_extractors.py`
- Create: `system/tests/fixtures/ingestion/sample.md`
- Create: `system/tests/fixtures/ingestion/sample.txt`
- Create: `system/tests/fixtures/ingestion/sample.html`
- Create: `system/tests/fixtures/ingestion/fake-pdftotext`

**Interfaces:**

- Consumes: A source `Path` under `inbox/raw/` and an optional PDF command path.
- Produces: `ExtractionResult` and `extract_text` from the Stable Interfaces table.

- [ ] **Step 1: Write failing extraction tests**

Cover direct UTF-8 Markdown/TXT reads, HTML text without script/style content, DOCX `word/document.xml` paragraphs, a PDF command invocation, unsupported suffixes, empty text, and a missing PDF command.

```python
def test_pdf_uses_explicit_command(self) -> None:
    result = extract_text(self.fixture("sample.pdf"), str(self.fixture("fake-pdftotext")))
    self.assertIn("PDF fixture text", result.text)
    self.assertEqual(result.extractor, "pdftotext")

def test_missing_pdf_extractor_is_explicit(self) -> None:
    with self.assertRaisesRegex(ExtractionUnavailable, "pdftotext"):
        extract_text(self.fixture("sample.pdf"), "/missing/pdftotext")
```

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_extractors -v
```

Expected: import failure for `vault_ops.extractors`.

- [ ] **Step 3: Implement format adapters**

Use `Path.read_text` for `.md` and `.txt`, `html.parser.HTMLParser` for `.html` and `.htm`, `zipfile.ZipFile` plus `xml.etree.ElementTree` for `.docx`, and `subprocess.run([pdf_command, str(path), "-"])` for `.pdf`.

```python
@dataclass(frozen=True)
class ExtractionResult:
    text: str
    extractor: str
    version: str

class ExtractionUnavailable(ValueError):
    pass

class ExtractionFailed(ValueError):
    pass
```

Normalize CRLF to LF, strip NUL characters, preserve paragraph boundaries, and reject an empty normalized result. Never write beside or inside the source file.

- [ ] **Step 4: Generate binary fixtures reproducibly**

Add a small fixture builder function inside `test_extractors.py` that writes DOCX and PDF test fixtures into a temporary directory. Do not hand-edit binary fixture bytes. Keep only text fixtures and `fake-pdftotext` in Git if generated binaries are not byte-stable.

- [ ] **Step 5: Run Task 2 verification**

```bash
python3 -m unittest system.tests.test_extractors -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all extractor tests pass and doctor exits 0.

- [ ] **Step 6: Commit Task 2**

```bash
git add system/scripts/vault_ops/extractors.py system/tests/test_extractors.py system/tests/fixtures/ingestion
git commit -m "feat(vault): extract supported source documents"
```

---

### Task 3: Source Registry, Run Manifest, and Idempotent Prepare

**Files:**

- Create: `system/scripts/vault_ops/ingestion.py`
- Create: `system/tests/test_ingestion.py`
- Create: `system/templates/source.md`
- Create: `inbox/raw/.gitkeep`
- Create: `inbox/quarantine/.gitkeep`
- Create: `sources/.gitkeep`
- Create: `wiki/notes/.gitkeep`
- Create: `wiki/ssot/.gitkeep`

**Interfaces:**

- Consumes: `extract_text`, root `inbox/raw/`, and the source template.
- Produces: `SourcePacket`, `RunManifest`, `prepare_run`, and `mark_run_applied` from the Stable Interfaces table.

- [ ] **Step 1: Write failing ingestion tests**

```python
def test_prepare_creates_one_packet_and_source_record(self) -> None:
    source = self.write_raw("brief.txt", "가격 정책은 프로젝트별로 다릅니다.\n")
    manifest = prepare_run(self.root, "run-20260731-001")
    self.assertEqual(len(manifest.packets), 1)
    packet = manifest.packets[0]
    self.assertEqual(packet.source_id, "source-" + sha256(source.read_bytes()).hexdigest())
    self.assertTrue((self.root / packet.extraction_path).is_file())
    self.assertTrue((self.root / "sources" / f"{packet.source_id}.md").is_file())

def test_prepare_is_idempotent_for_successful_hash(self) -> None:
    self.write_raw("brief.txt", "same content")
    first = prepare_run(self.root, "run-20260731-001")
    mark_run_applied(self.root, "run-20260731-001", tuple(packet.source_id for packet in first.packets))
    second = prepare_run(self.root, "run-20260731-002")
    self.assertEqual(len(first.packets), 1)
    self.assertEqual(len(second.packets), 0)
    self.assertEqual(second.skipped_duplicate, 1)
```

Also test deterministic source ordering, reuse of an extracted packet before apply, same-path changed content as a new source ID, unsupported extensions, extraction failure diagnostics, and byte-identical originals before and after prepare.

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_ingestion -v
```

Expected: import failure for `vault_ops.ingestion`.

- [ ] **Step 3: Implement source IDs and run storage**

Use these durable and disposable locations:

```text
sources/source-<full-sha256>.md
projects/osdn-system/.index/ingestion/runs/<run-id>/manifest.json
projects/osdn-system/.index/ingestion/runs/<run-id>/extracted/source-<full-sha256>.txt
projects/osdn-system/.index/ingestion/ledger.jsonl
inbox/quarantine/source-<full-sha256>.md
```

Reject run IDs outside `run-[0-9]{8}-[a-z0-9-]+`. Write manifest JSON atomically with a `.tmp` file and `Path.replace`.

- [ ] **Step 4: Render controlled source metadata**

Source documents use:

```yaml
---
id: source-<full-sha256>
type: source
status: processed
original_path: inbox/raw/<relative-path>
sha256: <full-sha256>
media_type: text/plain
extractor: text
extractor_version: "1"
ingested: 2026-07-31
---
# <original filename>
```

Do not copy full extracted text or original content into the durable source metadata file.

- [ ] **Step 5: Run Task 3 verification**

```bash
python3 -m unittest system.tests.test_ingestion system.tests.test_extractors -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass, originals remain unchanged, and doctor exits 0.

- [ ] **Step 6: Commit Task 3**

```bash
git add inbox sources wiki/notes wiki/ssot system/scripts/vault_ops/ingestion.py system/templates/source.md system/tests/test_ingestion.py
git commit -m "feat(vault): prepare idempotent ingestion runs"
```

---

### Task 4: Constrained LLM Proposal Contract

**Files:**

- Create: `system/scripts/vault_ops/proposals.py`
- Create: `system/tests/test_proposals.py`

**Interfaces:**

- Consumes: A Task 3 manifest, extracted text paths, existing note paths, and proposal JSON.
- Produces: `Evidence`, `NoteProposal`, `ProposalBatch`, and `load_and_validate_proposals` from the Stable Interfaces table.

- [ ] **Step 1: Write failing proposal validation tests**

Cover `create`, `enrich`, `review`, `conflict`, and `skip` operations. Include rejection of missing evidence, evidence not found verbatim in the source extraction, unsupported type/status/confidence, nonexistent project scope, direct SSOT targets, a target outside the vault, duplicate operations for one target, and a `create` proposal whose filename does not match type/topic.

```python
def test_rejects_evidence_not_in_source(self) -> None:
    proposal = self.proposal(evidence=[{"source_id": self.source_id, "excerpt": "invented"}])
    with self.assertRaisesRegex(ValueError, "evidence excerpt"):
        self.validate(proposal)

def test_rejects_ssot_target(self) -> None:
    proposal = self.proposal(target="wiki/ssot/pricing.md", operation="enrich")
    with self.assertRaisesRegex(ValueError, "notes target"):
        self.validate(proposal)
```

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_proposals -v
```

Expected: import failure for `vault_ops.proposals`.

- [ ] **Step 3: Implement strict JSON parsing**

Require top-level keys `schema_version`, `run_id`, and `items`. Reject unknown item keys. Use operation-specific requirements:

```python
OPERATIONS = frozenset({"create", "enrich", "review", "conflict", "skip"})
CONFIDENCE = frozenset({"high", "medium", "low"})

# create: target is null; body is required; deterministic code derives the path
# enrich: target is an existing notes file; body is null; only conditions and clarifications may be added
# review/conflict/skip: never write a note target
```

Every `create` and `enrich` item requires at least one `Evidence`. Verify each excerpt with exact substring matching against the packet's normalized extracted text. Reject `enrich` when `body` is non-null, and reject `create` when `body` is null or blank.

- [ ] **Step 4: Run Task 4 verification**

```bash
python3 -m unittest system.tests.test_proposals system.tests.test_naming -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass and doctor exits 0.

- [ ] **Step 5: Commit Task 4**

```bash
git add system/scripts/vault_ops/proposals.py system/tests/test_proposals.py
git commit -m "feat(vault): validate ingestion proposals"
```

---

### Task 5: Transactional Atomic-Note Writer

**Files:**

- Create: `system/scripts/vault_ops/note_writer.py`
- Create: `system/tests/test_note_writer.py`

**Interfaces:**

- Consumes: A validated `ProposalBatch`, `parse_document`, and `resolve_note_target`.
- Produces: `render_atomic_note`, `ApplyChange`, `ApplyResult`, `apply_proposal_batch`, `finalize_apply_result`, and `rollback_apply_result` from the Stable Interfaces table.

- [ ] **Step 1: Write failing writer tests**

```python
def test_create_renders_atomic_note_with_uuid_and_sources(self) -> None:
    result = apply_proposal_batch(self.root, self.create_batch(), date(2026, 7, 31))
    target = self.root / "wiki/notes/claim--project-ssot-precedence.md"
    text = target.read_text(encoding="utf-8")
    self.assertRegex(text, r"id: note-[0-9a-f-]{36}")
    self.assertIn(f'"[[{self.source_id}]]"', text)
    self.assertEqual(result.created, (target.relative_to(self.root),))

def test_failed_batch_restores_every_existing_target(self) -> None:
    before = self.existing_note.read_bytes()
    with self.assertRaisesRegex(ValueError, "forced validation failure"):
        apply_proposal_batch(self.root, self.batch_with_late_failure())
    self.assertEqual(self.existing_note.read_bytes(), before)
    self.assertFalse(self.new_target.exists())
```

Also test source/tag/related union during `enrich`, unchanged core title and first body paragraph, deterministic ordering, target collision fallback to `--<short-id>`, and zero writes for review/conflict/skip.

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_note_writer -v
```

Expected: import failure for `vault_ops.note_writer`.

- [ ] **Step 3: Implement rendering and UUID ownership**

Generate IDs with `note-{uuid.uuid4()}` inside deterministic code, never in the LLM proposal. Render metadata in the Task 1 key order. For `enrich`, preserve the existing `id`, `created`, H1, and core opening paragraph; merge only validated sources, tags, related links, `## 조건과 예외`, and `## 명확화` entries supplied through `conditions` and `clarifications`.

- [ ] **Step 4: Implement batch staging and rollback**

1. Render every changed target into the run's staging directory.
2. Parse every staged Markdown file with `parse_document`.
3. Snapshot existing target bytes in memory.
4. Replace targets in sorted path order.
5. If any replacement fails, restore snapshots and remove targets created by the failed batch.
6. Keep rollback snapshots under the run's disposable staging directory and return their references in `ApplyResult` after all replacements succeed.
7. `rollback_apply_result` restores snapshots and removes created targets; `finalize_apply_result` removes rollback snapshots after audit, report publication, and ledger update succeed.

- [ ] **Step 5: Run Task 5 verification**

```bash
python3 -m unittest system.tests.test_note_writer system.tests.test_proposals system.tests.test_metadata -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass and doctor exits 0.

- [ ] **Step 6: Commit Task 5**

```bash
git add system/scripts/vault_ops/note_writer.py system/tests/test_note_writer.py
git commit -m "feat(vault): apply atomic notes transactionally"
```

---

### Task 6: Review Reports, Audit, and Ingestion CLI

**Files:**

- Create: `system/scripts/vault_ops/reporting.py`
- Create: `system/tests/test_reporting.py`
- Create: `system/tests/test_ingestion_cli.py`
- Modify: `system/scripts/vault_ops/cli.py`
- Modify: `system/tests/test_audit.py`

**Interfaces:**

- Consumes: `prepare_run`, `load_and_validate_proposals`, `apply_proposal_batch`, `append_event`, and run/apply result dataclasses.
- Produces: `vault.py ingest prepare` and `vault.py ingest apply` commands plus concise Markdown reports.

- [ ] **Step 1: Write failing CLI and report tests**

Test exact commands:

```bash
python3 system/scripts/vault.py ingest prepare --run-id run-20260731-001
python3 system/scripts/vault.py ingest apply --run-id run-20260731-001 --proposal /absolute/path/proposal.json
```

Assert that prepare prints only the manifest relative path, apply prints changed note and report paths, repeated apply returns exit code 2 with `run already applied`, and invalid proposals produce no note or audit success event.

For reports, assert these headings and no extracted body text:

```markdown
# Ingestion run run-20260731-001
## Counts
## Changed notes
## Review queue
## Conflicts
## SSOT candidates
## Failures
```

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_reporting system.tests.test_ingestion_cli -v
```

Expected: missing reporting module and unrecognized `ingest` command.

- [ ] **Step 3: Implement report routing**

- Project-scoped items: `projects/<id>/outputs/ingestion/<run-id>.md`
- Global and unresolved items: `projects/osdn-system/outputs/ingestion/<run-id>.md`
- Persistent review queue: the matching output root's `review-queue.md`

Write reports atomically. Include source IDs and paths, but no evidence excerpt or full note body.

- [ ] **Step 4: Implement nested CLI dispatch**

Add an `ingest` parser with required `prepare` and `apply` subcommands. `prepare` accepts `--run-id` and optional `--pdf-command`; `apply` accepts `--run-id` and required `--proposal`. Resolve proposal paths, reject paths outside the vault or `/tmp`, and require that the proposal run ID equals the manifest run ID.

Call `ensure_audit_ready`, render reports into temporary files, and snapshot the current report and ledger bytes before changing notes. After note writes succeed, atomically publish the reports, call `mark_run_applied`, append the audit event, and call `finalize_apply_result`. If report publication, ledger update, or audit append fails, invoke `rollback_apply_result`, restore the prior report and ledger snapshots, and return an error. Do not leave a run marked applied after a downstream failure.

- [ ] **Step 5: Append one redacted batch audit event**

Use action `knowledge.ingest`, project `osdn-system`, result `success` or `failure`, source IDs in `sources`, and changed relative paths in `validation`. Never include proposal JSON or extracted text.

- [ ] **Step 6: Run Task 6 verification**

```bash
python3 -m unittest system.tests.test_reporting system.tests.test_ingestion_cli system.tests.test_audit -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass and doctor exits 0.

- [ ] **Step 7: Commit Task 6**

```bash
git add system/scripts/vault_ops/reporting.py system/scripts/vault_ops/cli.py system/tests/test_reporting.py system/tests/test_ingestion_cli.py system/tests/test_audit.py
git commit -m "feat(vault): expose ingestion workflow and reports"
```

---

### Task 7: Four-Level Search Priority

**Files:**

- Modify: `system/scripts/vault_ops/search.py`
- Modify: `system/tests/test_search.py`
- Modify: `system/tests/test_cli_workflows.py`

**Interfaces:**

- Consumes: Existing `SearchHit`, atomic metadata, project ID, and query.
- Produces: Project-default search over project SSOT, global SSOT, project notes, and global notes without reading other projects.

- [ ] **Step 1: Replace legacy scope tests with failing priority tests**

Create one matching document in each of these paths and assert exact ordering:

```python
expected = [
    "projects/alpha/ssot/pricing.md",
    "wiki/ssot/pricing.md",
    "projects/alpha/notes/claim--pricing.md",
    "wiki/notes/concept--pricing.md",
]
self.assertEqual([hit.path.as_posix() for hit in hits], expected)
```

Add tests proving that project `beta` never appears in alpha's default results and that a global-only query searches only `wiki/ssot` and `wiki/notes`.

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_search system.tests.test_cli_workflows -v
```

Expected: current project-only search omits Wiki results and ordering assertion fails.

- [ ] **Step 3: Implement explicit search tiers**

Replace broad recursive roots with these exact roots and base scores:

```python
tiers = (
    (project / "ssot", 400),
    (vault_root / "wiki" / "ssot", 300),
    (project / "notes", 200),
    (vault_root / "wiki" / "notes", 100),
)
```

For `scope="global"`, use only global SSOT and global notes. Preserve title/tag/body relevance bonuses and deterministic path tie-breaking.

- [ ] **Step 4: Run Task 7 verification**

```bash
python3 -m unittest system.tests.test_search system.tests.test_cli_workflows -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass and doctor exits 0.

- [ ] **Step 5: Commit Task 7**

```bash
git add system/scripts/vault_ops/search.py system/tests/test_search.py system/tests/test_cli_workflows.py
git commit -m "feat(vault): prioritize project and global knowledge"
```

---

### Task 8: Approval-Gated Global and Project SSOT Promotion

**Files:**

- Modify: `system/scripts/vault_ops/cli.py`
- Modify: `system/tests/test_cli_workflows.py`
- Modify: `.agents/skills/note-promote/SKILL.md`

**Interfaces:**

- Consumes: A sourced draft atomic note, exact target, scope, displayed diff, and explicit `--approval user`.
- Produces: Approved SSOT under `projects/<id>/ssot/` or `wiki/ssot/` plus a redacted audit event.

- [ ] **Step 1: Write failing promotion tests**

Add tests for:

- `--scope project --project alpha` promotion.
- `--scope global` promotion from `wiki/notes/` to `wiki/ssot/`.
- rejection without `--approval user`.
- rejection of a source outside the selected notes root.
- rejection of a target outside the selected SSOT root.
- acceptance of the five atomic types and rejection of `disputed` or source-less notes.

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_cli_workflows -v
```

Expected: current promote parser does not recognize `--scope global` and rejects atomic types.

- [ ] **Step 3: Refactor promotion target resolution**

Use `--scope` choices `project` and `global`. Require `--project` only for project scope. Resolve and validate source/target roots before reading files. Preserve the note body, set `type: ssot`, `status: approved`, `last_verified`, and source links.

- [ ] **Step 4: Expand the Skill approval contract**

The Skill must require this display before calling the CLI:

```text
Scope
Source note
Target SSOT
Supporting source IDs
Current-to-proposed diff
Conflicts and uncertainty
Exact files changed after approval
```

It must wait for the literal user response `승인` and then pass `--approval user`.

- [ ] **Step 5: Run Task 8 verification**

```bash
python3 -m unittest system.tests.test_cli_workflows system.tests.test_audit -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: all named tests pass and doctor exits 0.

- [ ] **Step 6: Commit Task 8**

```bash
git add system/scripts/vault_ops/cli.py system/tests/test_cli_workflows.py .agents/skills/note-promote/SKILL.md
git commit -m "feat(vault): promote global and project ssot safely"
```

---

### Task 9: Ingestion Diagnostics and Vault Structure

**Files:**

- Modify: `system/scripts/vault_ops/doctor.py`
- Modify: `system/tests/test_doctor.py`
- Modify: `system/templates/project/PROJECT.md`
- Create: `system/templates/project/outputs/ingestion/.gitkeep`

**Interfaces:**

- Consumes: Shared ingestion folders, source metadata, atomic-note parser, project capsules, and `shutil.which("pdftotext")`.
- Produces: Deterministic diagnostics for structure, ingestion schema, broken source links, invalid names, and PDF capability.

- [ ] **Step 1: Write failing doctor tests**

Add tests for missing shared `inbox/raw`, `sources`, `wiki/notes`, `wiki/ssot`; an invalid atomic filename; an atomic note whose source document does not exist; a malformed source record; and missing `pdftotext` reported as `warn`, not `fail`.

```python
def test_missing_pdf_extractor_is_warning(self) -> None:
    with patch("shutil.which", return_value=None):
        diagnostics = run_doctor(self.make_vault(), "alpha")
    self.assertTrue(any(item.check == "pdf-extractor" and item.status == "warn" for item in diagnostics))
    self.assertFalse(any(item.check == "pdf-extractor" and item.status == "fail" for item in diagnostics))
```

- [ ] **Step 2: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_doctor -v
```

Expected: current doctor does not report shared structure or ingestion diagnostics.

- [ ] **Step 3: Implement full and quick diagnostic boundaries**

Quick mode checks required paths and project manifests only. Full mode additionally parses source metadata and atomic notes, validates filenames and source links, and reports PDF availability. Ignore `.index/` contents because they are disposable.

- [ ] **Step 4: Run Task 9 verification**

```bash
python3 -m unittest system.tests.test_doctor -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: tests pass; local doctor may print a PDF warning but exits 0 while all failures are absent.

- [ ] **Step 5: Commit Task 9**

```bash
git add system/scripts/vault_ops/doctor.py system/tests/test_doctor.py system/templates/project/PROJECT.md system/templates/project/outputs/ingestion/.gitkeep
git commit -m "feat(vault): diagnose ingestion knowledge health"
```

---

### Task 10: Codex Knowledge-Ingest Skill and Policy Alignment

**Files:**

- Create: `.agents/skills/knowledge-ingest/SKILL.md`
- Modify: `AGENTS.md`
- Modify: `projects/osdn-system/PROJECT.md`
- Modify: `system/policies/ssot.md`
- Create: `system/policies/ingestion.md`
- Modify: `system/tests/test_guidance.py`
- Modify: `docs/superpowers/specs/2026-07-31-osdn-codex-knowledge-system-design.md`

**Interfaces:**

- Consumes: Task 6 CLI, `vault-search`, proposal JSON contract, and Task 8 promotion workflow.
- Produces: A user-facing command workflow that completes prepare → reason → validate/apply → report without direct SSOT writes.

- [ ] **Step 1: Obtain approval for protected guidance changes**

Show exact diffs proposed for `AGENTS.md` and `system/policies/` and wait for explicit approval. Approval from Task 1 does not automatically cover materially changed guidance text.

- [ ] **Step 2: Write failing guidance tests**

Assert that root guidance contains the four-level search order and shared inbox boundary, that `knowledge-ingest` is present, and that both SSOT policies require source, diff, and approval.

- [ ] **Step 3: Run tests and verify the red state**

```bash
python3 -m unittest system.tests.test_guidance -v
```

Expected: missing Skill and missing shared-ingestion guidance assertions.

- [ ] **Step 4: Write the Skill as a finite workflow**

The Skill must perform exactly these stages:

1. Run `ingest prepare` with a fresh run ID.
2. Read only the manifest and one extracted packet at a time.
3. Use `vault-search` with extracted keywords; never load whole folders.
4. Classify scope, type, operation, and evidence.
5. Write proposal JSON to the run directory using the Task 4 schema.
6. Run `ingest apply`.
7. Read the concise run report and tell the user counts, changed paths, conflicts, and SSOT candidates.
8. Stop before SSOT promotion and request separate approval through `note-promote`.

Include explicit stop conditions for missing project ID, ambiguous scope, unsupported file, extraction error, nonexistent evidence, and conflicting claims.

- [ ] **Step 5: Align policies and prior design**

Document that shared knowledge is searched automatically after project SSOT and before project notes, while other projects still require explicit user scope. Mark the superseded folder and search statements in the prior design; do not silently leave contradictory active rules.

- [ ] **Step 6: Run Task 10 verification**

```bash
python3 -m unittest system.tests.test_guidance -v
python3 system/scripts/vault.py doctor --project osdn-system
```

Expected: guidance tests pass and doctor exits 0 with no failures.

- [ ] **Step 7: Commit Task 10**

```bash
git add .agents/skills/knowledge-ingest/SKILL.md AGENTS.md projects/osdn-system/PROJECT.md system/policies/ssot.md system/policies/ingestion.md system/tests/test_guidance.py docs/superpowers/specs/2026-07-31-osdn-codex-knowledge-system-design.md
git commit -m "docs(vault): align ingestion and search policy"
```

---

### Task 11: End-to-End Acceptance and Recovery Verification

**Files:**

- Create: `system/tests/test_ingestion_end_to_end.py`
- Modify: `docs/OSDN_CODEX_SETUP.md`
- Modify: `projects/osdn-system/PROJECT.md`

**Interfaces:**

- Consumes: The complete prepare/proposal/apply/report/search/doctor workflow.
- Produces: Acceptance evidence for supported inputs, repeat runs, rollback, search order, and SSOT protection.

- [ ] **Step 1: Write the end-to-end test before changing documentation**

Build a temporary vault from templates, add one TXT, one Markdown, one HTML, one generated DOCX, and one PDF handled by the fake extractor. Run prepare, write a valid proposal with global and project notes plus one conflict, run apply twice, and assert:

```python
self.assertEqual(first_apply.returncode, 0)
self.assertEqual(second_apply.returncode, 2)
self.assertEqual(len(list((root / "wiki/notes").glob("*.md"))), 1)
self.assertEqual(len(list((root / "projects/alpha/notes").glob("*.md"))), 1)
self.assertFalse(list((root / "wiki/ssot").glob("*.md")))
self.assertIn("Conflicts", report.read_text(encoding="utf-8"))
self.assertEqual(raw_hashes_before, raw_hashes_after)
```

Add a separate forced-write-failure test proving all note targets roll back.

- [ ] **Step 2: Run the end-to-end test and verify the red state**

```bash
python3 -m unittest system.tests.test_ingestion_end_to_end -v
```

Expected: failure until all complete workflow assumptions are wired correctly.

- [ ] **Step 3: Make only integration fixes required by the test**

Do not add new behavior. Fix mismatched paths, interfaces, transaction ordering, or CLI return codes exposed by the test, then rerun until green.

- [ ] **Step 4: Document the exact operator workflow**

Add these commands and explanations to setup documentation:

```bash
cp /path/to/document.pdf inbox/raw/
python3 system/scripts/vault.py ingest prepare --run-id run-YYYYMMDD-name
# Codex knowledge-ingest Skill creates and validates the proposal.
python3 system/scripts/vault.py doctor --project osdn-system
```

Document how to install Poppler on macOS (`brew install poppler`), that PDF ingestion is quarantined when `pdftotext` is absent, where reports appear, and that SSOT requires a separate approval.

- [ ] **Step 5: Run the full verification suite**

```bash
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project osdn-system
git diff --check
```

Expected: all tests pass, doctor reports zero failures, and `git diff --check` exits 0.

- [ ] **Step 6: Inspect the final change set against the design**

Verify each of the 12 completion criteria in `docs/superpowers/specs/2026-07-31-llmwiki-ingestion-and-atomic-notes-design.md` against a test name or fresh command output. Record any unmet criterion instead of claiming completion.

- [ ] **Step 7: Commit Task 11**

```bash
git add system/tests/test_ingestion_end_to_end.py docs/OSDN_CODEX_SETUP.md projects/osdn-system/PROJECT.md
git commit -m "test(vault): verify llmwiki ingestion end to end"
```

---

## Final Execution Gate

Before claiming implementation complete:

1. Run the full verification suite from Task 11 again in the current checkout.
2. Run `git status --short` and account for every remaining file.
3. Show the user created notes, reports, warnings, and any skipped PDF capability.
4. Do not push, merge, delete source files, or promote SSOT without separate explicit approval.
