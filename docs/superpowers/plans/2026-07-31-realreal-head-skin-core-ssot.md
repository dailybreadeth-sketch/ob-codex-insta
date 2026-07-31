# Realreal Roscha Head Skin Core SSOT Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create and promote one approved operational SSOT for Realreal Roscha Head Skin.

**Architecture:** Build a review-only candidate from the product, policy, review, and strategy notes; preserve unverified product claims as source-reported, isolate the ingredient contradiction, and enforce channel-specific usage restrictions. Promote only after the `note-promote` source/target/diff approval gate.

**Tech Stack:** Markdown, Git, `rg`, `diff`, `system/scripts/vault.py`, `apply_patch`

## Global Constraints

- Target exactly `projects/realreal-roscha-head-skin/ssot/realreal-roscha-head-skin-core.md`.
- Follow `docs/superpowers/specs/2026-07-31-realreal-core-ssot-design.md`.
- Use IDs `HEAD-001` through `HEAD-015`; never reuse an ID for a different decision.
- Use only the controlled kind, authority, and usage values defined by the approved design.
- Keep product specifications source-reported unless the directly governing label, formulation, report, or certificate has been reviewed.
- Keep the purified-water and 96% plant-water conflict disputed and blocked.
- Treat customer and competitor findings as hypotheses, not product efficacy evidence.
- Do not create or modify the target SSOT until `note-promote` shows source, target, and diff and the user replies `승인`.
- Do not modify or delete source notes or raw sources.
- Do not stage unrelated working-tree changes.
- Before a Git checkpoint, confirm every referenced note and raw source is tracked; otherwise request checkpoint scope.
- Run `vault-doctor` for `realreal-roscha-head-skin` before every checkpoint.

---

## File Structure

- Create for review only: `outputs/ssot-candidates/realreal-roscha-head-skin-core.md`
- Create after approval: `projects/realreal-roscha-head-skin/ssot/realreal-roscha-head-skin-core.md`
- Modify after approval: `projects/realreal-roscha-head-skin/PROJECT.md`
- Consume:
  - `projects/realreal-roscha-head-skin/notes/entity--realreal-roscha-head-skin.md`
  - `projects/realreal-roscha-head-skin/notes/procedure--realreal-roscha-head-skin-use.md`
  - `projects/realreal-roscha-head-skin/notes/specification--realreal-roscha-head-skin-ingredients.md`
  - `projects/realreal-roscha-head-skin/notes/concept--realreal-roscha-head-skin-packaging.md`
  - `projects/realreal-roscha-head-skin/notes/concept--realreal-roscha-head-skin-conditioning.md`
  - `projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-marketing-compliance.md`
  - `projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-b2b-appendix.md`
  - `projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-review-derived-copy.md`
  - `projects/realreal-roscha-head-skin/notes/insight--realreal-roscha-head-skin-customer-experience-themes.md`
  - `projects/realreal-roscha-head-skin/notes/strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md`

### Task 1: Build and validate the review candidate

**Files:**

- Create: `outputs/ssot-candidates/realreal-roscha-head-skin-core.md`
- Read: the ten source notes listed above

**Interfaces:**

- Consumes: approved design revision 2 and the ten project notes.
- Produces: a review candidate that makes product uncertainty, B2B/B2C boundaries, and blocked claims explicit.

- [ ] **Step 1: Verify declared sources**

Run:

```bash
test -f projects/realreal-roscha-head-skin/notes/entity--realreal-roscha-head-skin.md
test -f projects/realreal-roscha-head-skin/notes/procedure--realreal-roscha-head-skin-use.md
test -f projects/realreal-roscha-head-skin/notes/specification--realreal-roscha-head-skin-ingredients.md
test -f projects/realreal-roscha-head-skin/notes/concept--realreal-roscha-head-skin-packaging.md
test -f projects/realreal-roscha-head-skin/notes/concept--realreal-roscha-head-skin-conditioning.md
test -f projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-marketing-compliance.md
test -f projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-b2b-appendix.md
test -f projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-review-derived-copy.md
test -f projects/realreal-roscha-head-skin/notes/insight--realreal-roscha-head-skin-customer-experience-themes.md
test -f projects/realreal-roscha-head-skin/notes/strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md
```

Expected: every command exits `0`.

- [ ] **Step 2: Create the candidate using this exact claim registry**

Use `apply_patch`. Front matter must contain `type: ssot`, `status: approved`, `owner: project-owner`, `last_verified: 2026-07-31`, and all ten note paths under `sources`.

| ID | Kind | Canonical decision | Authority | Usage | Primary note |
| --- | --- | --- | --- | --- | --- |
| HEAD-001 | fact | Treat the product name and leave-in scalp-and-hair toner category as source-reported pending current label confirmation. | source-reported | conditional | `entity--realreal-roscha-head-skin.md` |
| HEAD-002 | fact | Treat 500 ml, KRW 69,000, bubble foam, and pH 5.5 as source-reported specifications. | source-reported | conditional | `entity--realreal-roscha-head-skin.md` |
| HEAD-003 | fact | Use the five-step post-shampoo leave-in procedure only after current label and dosing confirmation. | source-reported | conditional | `procedure--realreal-roscha-head-skin-use.md` |
| HEAD-004 | fact | Keep purified-water presence and the 96% plant-water claim unresolved because the same source contradicts itself. | disputed | blocked | `specification--realreal-roscha-head-skin-ingredients.md` |
| HEAD-005 | fact | Treat aluminum barrier, recyclability, GRS certification, and refill claims as unverified. | source-reported | blocked | `concept--realreal-roscha-head-skin-packaging.md` |
| HEAD-006 | fact | Treat conditioning ingredients as source-reported and sensory benefits as conditional raw-material characteristics only. | source-reported | conditional | `concept--realreal-roscha-head-skin-conditioning.md` |
| HEAD-007 | policy | Block treatment, improvement, hair-loss prevention, hair-growth, face-lifting, confirmed SNU collaboration, and confirmed microbiome-clinical language. | approved | blocked | `policy--realreal-roscha-head-skin-marketing-compliance.md` |
| HEAD-008 | policy | Permit numerical cooling, redness, odor, moisture, or similar language only with direct evidence, current regulatory review, and required raw-material limitation wording. | approved | conditional | `policy--realreal-roscha-head-skin-marketing-compliance.md` |
| HEAD-009 | policy | Block safety reassurance for pregnancy, breastfeeding, cancer recovery, or immediately post-procedure use until professional evidence exists. | approved | blocked | `policy--realreal-roscha-head-skin-marketing-compliance.md` |
| HEAD-010 | policy | Restrict clinical and test figures in the B2B appendix to approved B2B, IR, or academic contexts after original reports are obtained. | approved | conditional | `policy--realreal-roscha-head-skin-b2b-appendix.md` |
| HEAD-011 | policy | Block B2B appendix figures, especially face-lifting figures, from B2C detail pages, social media, and blogs. | approved | blocked | `policy--realreal-roscha-head-skin-b2b-appendix.md` |
| HEAD-012 | policy | Allow customer quotations only after original-link, consent, advertising-disclosure, and edit-history checks. | approved | conditional | `policy--realreal-roscha-head-skin-review-derived-copy.md` |
| HEAD-013 | policy | Block causal, guaranteed, medical, 100% oil-free, and generalized efficacy interpretations derived from reviews. | approved | blocked | `policy--realreal-roscha-head-skin-review-derived-copy.md` |
| HEAD-014 | hypothesis | Keep customer experience themes as interview and survey hypotheses, not advertising evidence. | source-reported | internal-only | `insight--realreal-roscha-head-skin-customer-experience-themes.md` |
| HEAD-015 | hypothesis | Keep the competitor unmet-need and post-shampoo opportunity as a strategy hypothesis pending reproducible data and customer research. | source-reported | internal-only | `strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md` |

The body must contain: purpose and scope, current operating baseline, claim table, channel restrictions, contradictions and evidence gaps, review triggers, and linked notes/raw sources.

- [ ] **Step 3: Validate schema and row count**

Run:

```bash
rg -c '^\| HEAD-[0-9]{3} ' outputs/ssot-candidates/realreal-roscha-head-skin-core.md
rg -n 'TB.D|TO.DO|__[A-Z]+__' outputs/ssot-candidates/realreal-roscha-head-skin-core.md
rg -n 'HEAD-004.*disputed.*blocked|HEAD-014.*source-reported.*internal-only|HEAD-015.*source-reported.*internal-only' outputs/ssot-candidates/realreal-roscha-head-skin-core.md
```

Expected: first command prints `15`; second finds nothing and exits `1`; third finds all three required safety rows.

- [ ] **Step 4: Run the promotion review gate**

Invoke `note-promote`. Show the ten source notes and raw links, target path, and candidate-versus-empty-target diff.

Expected: stop until the user replies exactly `승인`.

### Task 2: Promote, index, verify, and checkpoint

**Files:**

- Create: `projects/realreal-roscha-head-skin/ssot/realreal-roscha-head-skin-core.md`
- Modify: `projects/realreal-roscha-head-skin/PROJECT.md`
- Remove after exact-match verification: `outputs/ssot-candidates/realreal-roscha-head-skin-core.md`

**Interfaces:**

- Consumes: the user-approved candidate from Task 1.
- Produces: the authoritative product SSOT and discoverable project entry point.

- [ ] **Step 1: Create the target from the approved candidate**

Use `apply_patch` and preserve the approved content exactly.

- [ ] **Step 2: Update the project entry point**

Replace `승인된 SSOT 없음.` in `projects/realreal-roscha-head-skin/PROJECT.md` with:

```markdown
[로스카 헤드스킨 코어 SSOT](ssot/realreal-roscha-head-skin-core.md)
```

- [ ] **Step 3: Prove candidate and target match**

Run:

```bash
diff -u outputs/ssot-candidates/realreal-roscha-head-skin-core.md projects/realreal-roscha-head-skin/ssot/realreal-roscha-head-skin-core.md
```

Expected: no output and exit `0`.

- [ ] **Step 4: Remove the review-only candidate**

Use `apply_patch`; do not stage unrelated `outputs/` files.

- [ ] **Step 5: Validate health and source provenance**

Run:

```bash
python3 system/scripts/vault.py doctor --project realreal-roscha-head-skin
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/entity--realreal-roscha-head-skin.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/procedure--realreal-roscha-head-skin-use.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/specification--realreal-roscha-head-skin-ingredients.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/concept--realreal-roscha-head-skin-packaging.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/concept--realreal-roscha-head-skin-conditioning.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-marketing-compliance.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-b2b-appendix.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/policy--realreal-roscha-head-skin-review-derived-copy.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/insight--realreal-roscha-head-skin-customer-experience-themes.md
git ls-files --error-unmatch projects/realreal-roscha-head-skin/notes/strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md
git ls-files --error-unmatch inbox/raw/2026-07-31--product-realreal-roscha-head-skin.md
git ls-files --error-unmatch inbox/raw/2026-07-31--customer-reviews-realreal-roscha-head-skin.md
git ls-files --error-unmatch inbox/raw/2026-07-31--competitor-premium-shampoo-review-analysis.html
```

Expected: all commands exit `0`. If provenance fails, do not commit; request checkpoint scope with the exact dependency list.

- [ ] **Step 6: Commit only the promoted SSOT and project index**

Run:

```bash
git add projects/realreal-roscha-head-skin/ssot/realreal-roscha-head-skin-core.md projects/realreal-roscha-head-skin/PROJECT.md
git diff --cached --check
git commit -m "docs(head-skin): promote core SSOT"
```

Expected: one source-complete checkpoint containing the SSOT and PROJECT.md.
