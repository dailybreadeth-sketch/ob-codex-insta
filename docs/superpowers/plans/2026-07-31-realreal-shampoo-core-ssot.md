# Realreal Roscha Shampoo Core SSOT Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create and promote one approved operational SSOT for Realreal Roscha Shampoo.

**Architecture:** Build a review-only candidate from seven existing product notes, distinguish label-level facts from unverified formulation, COA, MSDS, and pricing claims, and encode marketing restrictions as operating policy. Promote only after the `note-promote` approval gate.

**Tech Stack:** Markdown, Git, `rg`, `diff`, `system/scripts/vault.py`, `apply_patch`

## Global Constraints

- Target exactly `projects/realreal-roscha-shampoo/ssot/realreal-roscha-shampoo-core.md`.
- Follow `docs/superpowers/specs/2026-07-31-realreal-core-ssot-design.md`.
- Use IDs `SHAMPOO-001` through `SHAMPOO-014`; never reuse an ID for a different decision.
- Use only the controlled kind, authority, and usage values defined by the approved design.
- Keep formulation, COA, MSDS, certification, and safety claims source-reported until their governing originals are reviewed.
- Treat pricing and rewards as provisional operating data, not durable product facts.
- Do not create or modify the target SSOT until `note-promote` shows source, target, and diff and the user replies `승인`.
- Do not modify or delete source notes or raw sources.
- Do not stage unrelated working-tree changes.
- Before a Git checkpoint, confirm every referenced note and raw source is tracked; otherwise request checkpoint scope.
- Run `vault-doctor` for `realreal-roscha-shampoo` before every checkpoint.

---

## File Structure

- Create for review only: `outputs/ssot-candidates/realreal-roscha-shampoo-core.md`
- Create after approval: `projects/realreal-roscha-shampoo/ssot/realreal-roscha-shampoo-core.md`
- Modify after approval: `projects/realreal-roscha-shampoo/PROJECT.md`
- Consume:
  - `projects/realreal-roscha-shampoo/notes/entity--realreal-roscha-shampoo.md`
  - `projects/realreal-roscha-shampoo/notes/procedure--realreal-roscha-shampoo-use-and-precautions.md`
  - `projects/realreal-roscha-shampoo/notes/concept--realreal-roscha-shampoo-formulation.md`
  - `projects/realreal-roscha-shampoo/notes/specification--realreal-roscha-shampoo-ingredient-composition.md`
  - `projects/realreal-roscha-shampoo/notes/specification--realreal-roscha-shampoo-quality-safety.md`
  - `projects/realreal-roscha-shampoo/notes/policy--realreal-roscha-shampoo-marketing-compliance.md`
  - `projects/realreal-roscha-shampoo/notes/pricing--realreal-roscha-shampoo-wadiz-rewards.md`

### Task 1: Build and validate the review candidate

**Files:**

- Create: `outputs/ssot-candidates/realreal-roscha-shampoo-core.md`
- Read: the seven source notes listed above

**Interfaces:**

- Consumes: approved design revision 2 and the seven project notes.
- Produces: a review candidate separating product identity, formulation, quality, safety, compliance, and provisional pricing decisions.

- [ ] **Step 1: Verify declared sources**

Run:

```bash
test -f projects/realreal-roscha-shampoo/notes/entity--realreal-roscha-shampoo.md
test -f projects/realreal-roscha-shampoo/notes/procedure--realreal-roscha-shampoo-use-and-precautions.md
test -f projects/realreal-roscha-shampoo/notes/concept--realreal-roscha-shampoo-formulation.md
test -f projects/realreal-roscha-shampoo/notes/specification--realreal-roscha-shampoo-ingredient-composition.md
test -f projects/realreal-roscha-shampoo/notes/specification--realreal-roscha-shampoo-quality-safety.md
test -f projects/realreal-roscha-shampoo/notes/policy--realreal-roscha-shampoo-marketing-compliance.md
test -f projects/realreal-roscha-shampoo/notes/pricing--realreal-roscha-shampoo-wadiz-rewards.md
```

Expected: every command exits `0`.

- [ ] **Step 2: Create the candidate using this exact claim registry**

Use `apply_patch`. Front matter must contain `type: ssot`, `status: approved`, `owner: project-owner`, `last_verified: 2026-07-31`, and all seven note paths under `sources`.

| ID | Kind | Canonical decision | Authority | Usage | Primary note |
| --- | --- | --- | --- | --- | --- |
| SHAMPOO-001 | fact | Treat product name, 500 ml size, bubble-foam cleanser category, and KRW 69,000 MSRP as source-reported until the current label and operating price are confirmed. | source-reported | conditional | `entity--realreal-roscha-shampoo.md` |
| SHAMPOO-002 | fact | Treat B2C/B2B naming, manufacturer, responsible seller, aluminum can, and metered pump as source-reported. | source-reported | conditional | `entity--realreal-roscha-shampoo.md` |
| SHAMPOO-003 | fact | Use the wet, apply foam, massage, and rinse procedure only after current label confirmation. | source-reported | conditional | `procedure--realreal-roscha-shampoo-use-and-precautions.md` |
| SHAMPOO-004 | fact | Use source-reported precautions only after comparison with the current legal label requirements. | source-reported | conditional | `procedure--realreal-roscha-shampoo-use-and-precautions.md` |
| SHAMPOO-005 | fact | Treat plant-water base and instant bubble-foam formulation as source-reported product concepts. | source-reported | conditional | `concept--realreal-roscha-shampoo-formulation.md` |
| SHAMPOO-006 | fact | Block quantified 1 g dosing, rinse-time reduction, water saving, irritation blocking, pore adsorption, and preservative-reduction claims until direct evidence exists. | source-reported | blocked | `concept--realreal-roscha-shampoo-formulation.md` |
| SHAMPOO-007 | fact | Treat the 34-ingredient, 100% formulation and individual percentages as source-reported until manufacturer formulation and ingredient specifications are obtained. | source-reported | blocked | `specification--realreal-roscha-shampoo-ingredient-composition.md` |
| SHAMPOO-008 | fact | Keep Lot BC451Q manufacture date, expiry, pH, density, and microbial results internal until the original COA is reviewed. | source-reported | internal-only | `specification--realreal-roscha-shampoo-quality-safety.md` |
| SHAMPOO-009 | fact | Block non-irritating, flash-point, transport, sterile, and general safety claims until original MSDS and regulatory documents are reviewed. | source-reported | blocked | `specification--realreal-roscha-shampoo-quality-safety.md` |
| SHAMPOO-010 | policy | Block hair-loss treatment or prevention, hair growth, disease improvement, inflammation treatment, sterilization, face-lifting, wrinkle, and contour claims. | approved | blocked | `policy--realreal-roscha-shampoo-marketing-compliance.md` |
| SHAMPOO-011 | policy | Allow scalp-cleansing, mild acidic cleansing, and fresh scalp-balance language only after current substantiation and regulatory review. | approved | conditional | `policy--realreal-roscha-shampoo-marketing-compliance.md` |
| SHAMPOO-012 | policy | Require `원료적 특성에 한함` when permitted raw-material characteristics are mentioned. | approved | conditional | `policy--realreal-roscha-shampoo-marketing-compliance.md` |
| SHAMPOO-013 | policy | Block claims of confirmed SNU clinical work or joint development unless formal evidence exists. | approved | blocked | `policy--realreal-roscha-shampoo-marketing-compliance.md` |
| SHAMPOO-014 | fact | Keep Wadiz reward prices, discounts, gifts, and shipping terms as provisional plan data requiring confirmation at publication. | source-reported | internal-only | `pricing--realreal-roscha-shampoo-wadiz-rewards.md` |

The body must contain: purpose and scope, current operating baseline, claim table, allowed/conditional/blocked guidance, evidence gaps, pricing review trigger, and linked notes/raw sources.

- [ ] **Step 3: Validate schema and row count**

Run:

```bash
rg -c '^\| SHAMPOO-[0-9]{3} ' outputs/ssot-candidates/realreal-roscha-shampoo-core.md
rg -n 'TB.D|TO.DO|__[A-Z]+__' outputs/ssot-candidates/realreal-roscha-shampoo-core.md
rg -n 'SHAMPOO-007.*source-reported.*blocked|SHAMPOO-008.*source-reported.*internal-only|SHAMPOO-009.*source-reported.*blocked' outputs/ssot-candidates/realreal-roscha-shampoo-core.md
```

Expected: first command prints `14`; second finds nothing and exits `1`; third finds all three evidence-control rows.

- [ ] **Step 4: Run the promotion review gate**

Invoke `note-promote`. Show the seven source notes and raw links, target path, and candidate-versus-empty-target diff.

Expected: stop until the user replies exactly `승인`.

### Task 2: Promote, index, verify, and checkpoint

**Files:**

- Create: `projects/realreal-roscha-shampoo/ssot/realreal-roscha-shampoo-core.md`
- Modify: `projects/realreal-roscha-shampoo/PROJECT.md`
- Remove after exact-match verification: `outputs/ssot-candidates/realreal-roscha-shampoo-core.md`

**Interfaces:**

- Consumes: the user-approved candidate from Task 1.
- Produces: the authoritative product SSOT and discoverable project entry point.

- [ ] **Step 1: Create the target from the approved candidate**

Use `apply_patch` and preserve the approved content exactly.

- [ ] **Step 2: Update the project entry point**

Replace `승인된 SSOT 없음.` in `projects/realreal-roscha-shampoo/PROJECT.md` with:

```markdown
[로스카 샴푸 코어 SSOT](ssot/realreal-roscha-shampoo-core.md)
```

- [ ] **Step 3: Prove candidate and target match**

Run:

```bash
diff -u outputs/ssot-candidates/realreal-roscha-shampoo-core.md projects/realreal-roscha-shampoo/ssot/realreal-roscha-shampoo-core.md
```

Expected: no output and exit `0`.

- [ ] **Step 4: Remove the review-only candidate**

Use `apply_patch`; do not stage unrelated `outputs/` files.

- [ ] **Step 5: Validate health and source provenance**

Run:

```bash
python3 system/scripts/vault.py doctor --project realreal-roscha-shampoo
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/entity--realreal-roscha-shampoo.md
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/procedure--realreal-roscha-shampoo-use-and-precautions.md
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/concept--realreal-roscha-shampoo-formulation.md
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/specification--realreal-roscha-shampoo-ingredient-composition.md
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/specification--realreal-roscha-shampoo-quality-safety.md
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/policy--realreal-roscha-shampoo-marketing-compliance.md
git ls-files --error-unmatch projects/realreal-roscha-shampoo/notes/pricing--realreal-roscha-shampoo-wadiz-rewards.md
git ls-files --error-unmatch inbox/raw/2026-07-31--product-realreal-roscha-shampoo.md
```

Expected: all commands exit `0`. If provenance fails, do not commit; request checkpoint scope with the exact dependency list.

- [ ] **Step 6: Commit only the promoted SSOT and project index**

Run:

```bash
git add projects/realreal-roscha-shampoo/ssot/realreal-roscha-shampoo-core.md projects/realreal-roscha-shampoo/PROJECT.md
git diff --cached --check
git commit -m "docs(shampoo): promote core SSOT"
```

Expected: one source-complete checkpoint containing the SSOT and PROJECT.md.
