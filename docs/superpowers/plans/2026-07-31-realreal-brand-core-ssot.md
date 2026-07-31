# Realreal Brand Core SSOT Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create and promote one approved operational SSOT for the Realreal brand.

**Architecture:** Build a review-only candidate from five existing project notes, classify every canonical statement by kind, authority status, and usage status, then use the `note-promote` source/target/diff approval gate before creating the project SSOT. Keep detailed evidence in notes and expose only approved operating decisions in the core file.

**Tech Stack:** Markdown, Git, `rg`, `diff`, `system/scripts/vault.py`, `apply_patch`

## Global Constraints

- Target exactly `projects/realreal-brand/ssot/realreal-brand-core.md`.
- Follow `docs/superpowers/specs/2026-07-31-realreal-core-ssot-design.md`.
- Use IDs `BRAND-001` through `BRAND-009`; never reuse an ID for a different decision.
- Use only `fact`, `policy`, or `hypothesis` for kind.
- Use only `verified`, `approved`, `source-reported`, or `disputed` for authority status.
- Use only `allowed`, `conditional`, `blocked`, or `internal-only` for usage status.
- Do not mark product or market claims `verified` without direct primary evidence.
- Do not create or modify the target SSOT until `note-promote` has shown source, target, and diff and the user has replied `승인`.
- Do not modify or delete source notes or raw sources.
- Do not stage unrelated working-tree changes.
- Before a Git checkpoint, confirm every referenced note and raw source is tracked; if not, show the dependency list and request checkpoint scope instead of committing a source-incomplete SSOT.
- Run `vault-doctor` for `realreal-brand` before every checkpoint.

---

## File Structure

- Create for review only: `outputs/ssot-candidates/realreal-brand-core.md`
- Create after approval: `projects/realreal-brand/ssot/realreal-brand-core.md`
- Modify after approval: `projects/realreal-brand/PROJECT.md`
- Consume: `projects/realreal-brand/notes/entity--realreal-brand.md`
- Consume: `projects/realreal-brand/notes/concept--realreal-brand-values.md`
- Consume: `projects/realreal-brand/notes/concept--realreal-brand-manifesto.md`
- Consume: `projects/realreal-brand/notes/strategy--realreal-brand-positioning.md`
- Consume: `projects/realreal-brand/notes/policy--realreal-brand-voice-and-claims.md`

### Task 1: Build and validate the review candidate

**Files:**

- Create: `outputs/ssot-candidates/realreal-brand-core.md`
- Read: the five source notes listed above

**Interfaces:**

- Consumes: approved design revision 2 and the five project notes.
- Produces: a review candidate with the exact front matter, sections, IDs, and source links needed for promotion.

- [ ] **Step 1: Verify every declared source exists**

Run:

```bash
test -f projects/realreal-brand/notes/entity--realreal-brand.md
test -f projects/realreal-brand/notes/concept--realreal-brand-values.md
test -f projects/realreal-brand/notes/concept--realreal-brand-manifesto.md
test -f projects/realreal-brand/notes/strategy--realreal-brand-positioning.md
test -f projects/realreal-brand/notes/policy--realreal-brand-voice-and-claims.md
```

Expected: every command exits `0`.

- [ ] **Step 2: Create the candidate using this exact claim registry**

Use `apply_patch`. Front matter must contain `type: ssot`, `status: approved`, `owner: project-owner`, `last_verified: 2026-07-31`, and all five note paths under `sources`.

| ID | Kind | Canonical decision | Authority | Usage | Primary note |
| --- | --- | --- | --- | --- | --- |
| BRAND-001 | policy | Define Realreal as a premium headcare brand managing roots, scalp, and hair as one care domain. | approved | allowed | `entity--realreal-brand.md` |
| BRAND-002 | policy | Use `비우면, 자연이 채운다` and `Less Is Natural` as representative slogans. | approved | allowed | `entity--realreal-brand.md` |
| BRAND-003 | policy | Adopt Less Is Natural, Head Skinification, and The Aluminum Standard as brand values. | approved | conditional | `concept--realreal-brand-values.md` |
| BRAND-004 | policy | Prefer the narrative of removing excess, treating scalp as an environment for balance, and using “headcare” over “haircare.” | approved | allowed | `concept--realreal-brand-manifesto.md` |
| BRAND-005 | hypothesis | Treat customers concerned with scalp odor or oiliness, premium wellness routines, and sustainable consumption as target hypotheses. | source-reported | internal-only | `strategy--realreal-brand-positioning.md` |
| BRAND-006 | policy | Use High-End Headcare Premium as the current positioning direction. | approved | conditional | `strategy--realreal-brand-positioning.md` |
| BRAND-007 | policy | Use a calm, sensory, non-exaggerated voice and prefer words such as 산뜻함, 결, 리추얼, 밸런스, and 여백. | approved | allowed | `policy--realreal-brand-voice-and-claims.md` |
| BRAND-008 | policy | Block miracle, explosive, perfect, instant-solution, treatment, hair-loss prevention, and disease-improvement language. | approved | blocked | `policy--realreal-brand-voice-and-claims.md` |
| BRAND-009 | policy | Block face-line, microbiome-balance, purified-water, and plant-water ratio claims until current product evidence and regulatory review exist. | approved | blocked | `policy--realreal-brand-voice-and-claims.md` |

The body must contain: purpose and scope, current operating baseline, the claim table, allowed/conditional/blocked guidance, evidence gaps, review triggers, and linked notes/raw sources.

- [ ] **Step 3: Validate schema and row count**

Run:

```bash
rg -c '^\| BRAND-[0-9]{3} ' outputs/ssot-candidates/realreal-brand-core.md
rg -n 'fact|policy|hypothesis|verified|approved|source-reported|disputed|allowed|conditional|blocked|internal-only' outputs/ssot-candidates/realreal-brand-core.md
rg -n 'TB.D|TO.DO|__[A-Z]+__' outputs/ssot-candidates/realreal-brand-core.md
```

Expected: first command prints `9`; second finds the controlled vocabulary; third finds nothing and exits `1`.

- [ ] **Step 4: Run the promotion review gate**

Invoke `note-promote`. Show:

- Sources: the five source notes and their raw-source links.
- Target: `projects/realreal-brand/ssot/realreal-brand-core.md`.
- Diff: candidate versus an empty target.

Expected: stop and wait until the user replies exactly `승인`.

### Task 2: Promote, index, verify, and checkpoint

**Files:**

- Create: `projects/realreal-brand/ssot/realreal-brand-core.md`
- Modify: `projects/realreal-brand/PROJECT.md`
- Remove after exact-match verification: `outputs/ssot-candidates/realreal-brand-core.md`

**Interfaces:**

- Consumes: the user-approved candidate from Task 1.
- Produces: the authoritative project SSOT and a discoverable PROJECT.md entry.

- [ ] **Step 1: Create the target from the approved candidate**

Use `apply_patch` to create the target with byte-for-byte equivalent Markdown content. Do not introduce claims that were absent from the approved diff.

- [ ] **Step 2: Update the project entry point**

Replace `승인된 SSOT 없음.` in `projects/realreal-brand/PROJECT.md` with:

```markdown
[레알레알 브랜드 코어 SSOT](ssot/realreal-brand-core.md)
```

- [ ] **Step 3: Prove the promoted content matches the candidate**

Run:

```bash
diff -u outputs/ssot-candidates/realreal-brand-core.md projects/realreal-brand/ssot/realreal-brand-core.md
```

Expected: no output and exit `0`.

- [ ] **Step 4: Remove the review-only candidate**

Use `apply_patch` to delete `outputs/ssot-candidates/realreal-brand-core.md`. Do not stage any other file under `outputs/`.

- [ ] **Step 5: Validate project health and dependency provenance**

Run:

```bash
python3 system/scripts/vault.py doctor --project realreal-brand
git ls-files --error-unmatch projects/realreal-brand/notes/entity--realreal-brand.md
git ls-files --error-unmatch projects/realreal-brand/notes/concept--realreal-brand-values.md
git ls-files --error-unmatch projects/realreal-brand/notes/concept--realreal-brand-manifesto.md
git ls-files --error-unmatch projects/realreal-brand/notes/strategy--realreal-brand-positioning.md
git ls-files --error-unmatch projects/realreal-brand/notes/policy--realreal-brand-voice-and-claims.md
git ls-files --error-unmatch inbox/raw/2026-07-31--brand-realreal-guidelines.md
git ls-files --error-unmatch inbox/raw/2026-07-31--brand-realreal-manifesto.md
```

Expected: all commands exit `0`. If a `git ls-files` command fails, do not commit; report the untracked dependency and request checkpoint scope.

- [ ] **Step 6: Commit only the promoted SSOT and project index**

Run:

```bash
git add projects/realreal-brand/ssot/realreal-brand-core.md projects/realreal-brand/PROJECT.md
git diff --cached --check
git commit -m "docs(brand): promote core SSOT"
```

Expected: one commit containing exactly the target SSOT and PROJECT.md, after source provenance is tracked.
