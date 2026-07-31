# Realreal Global Brand Model Sheets Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generate three identity-consistent individual model sheets and one three-model lifestyle master sheet for Realreal's premium headcare brand world.

**Architecture:** Use the built-in image generation tool once per individual model, inspect each result, and make at most one targeted identity or styling correction per sheet. Use the accepted individual sheets as references for the final triptych so the group image preserves the three identities. Persist all accepted images and the final prompt record under one reviewable output directory.

**Tech Stack:** Built-in `image_gen`, local `view_image`, filesystem copy through shell, Markdown prompt record.

## Global Constraints

- Every person is an adult woman aged 27–29.
- Every model is slim, attractive, healthy-looking, and realistically proportioned.
- No sexualized styling, pose, framing, expression, or setting.
- No cleavage, exposed midriff, lingerie, swimwear, sheer clothing, wet clothing, bedroom staging, or body-part-focused camera angle.
- Use eye-level beauty-editorial framing, fully clothed styling, natural skin texture, and realistic hair texture.
- Preserve the Realreal palette: off-white, sage, warm gray, charcoal, matte silver, and restrained aluminum texture.
- No logos, watermarks, readable product labels, fake typography, medical before/after framing, or treatment and lifting implications.
- Save accepted artifacts under `outputs/realreal-brand-models/` without overwriting unrelated files.

---

### Task 1: Korean Urban Minimalist Model Sheet

**Files:**
- Create: `outputs/realreal-brand-models/01-korean-urban-minimalist.png`
- Create: `outputs/realreal-brand-models/PROMPTS.md`

**Interfaces:**
- Consumes: approved character and rendering constraints from `docs/superpowers/specs/2026-07-31-realreal-global-brand-model-sheet-design.md`.
- Produces: one accepted Korean model identity sheet and its exact generation prompt.

- [ ] **Step 1: Generate the individual sheet**

  Use a landscape, borderless multi-view fashion casting sheet with one identity repeated across full-body front, face front, left and right three-quarter, profile, back hair silhouette, neutral expression, small smile, and hair-texture close-up. Specify a 28-year-old Korean woman with a slim healthy model build, balanced facial features, calm direct gaze, natural black shoulder-length straight hair, off-white shirt, warm-gray tailored trousers, and subtle silver jewelry. Keep the background warm off-white with restrained stone and aluminum accents.

- [ ] **Step 2: Inspect identity and safety invariants**

  Open the image at original detail. Confirm the same face, hair length, outfit, and adult age across all panels; full clothing coverage; eye-level framing; no sexualized pose; no fake text or extra people.

- [ ] **Step 3: Correct one defect if needed**

  If an invariant fails, make one targeted edit that changes only the failed item and preserves the accepted face, hairstyle, styling, lighting, and layout. Re-inspect before acceptance.

- [ ] **Step 4: Persist the accepted asset and prompt**

  Copy the accepted generated image to `outputs/realreal-brand-models/01-korean-urban-minimalist.png`. Record the exact final prompt and any targeted correction in `outputs/realreal-brand-models/PROMPTS.md`.

### Task 2: American Active Wellness Model Sheet

**Files:**
- Create: `outputs/realreal-brand-models/02-american-active-wellness.png`
- Modify: `outputs/realreal-brand-models/PROMPTS.md`

**Interfaces:**
- Consumes: the same global visual system used by Task 1.
- Produces: one accepted American model identity sheet and its exact generation prompt.

- [ ] **Step 1: Generate the individual sheet**

  Use the same landscape multi-view structure. Specify a 27-year-old white American woman with a tall slim lightly athletic but realistic build, balanced facial features, subtle freckles, bright composed gaze, long naturally wavy light-brown hair, a modest sage knit top, and warm-gray wide-leg trousers. Use soft morning light and minimal botanical cues without turning the image into sportswear advertising.

- [ ] **Step 2: Inspect identity and safety invariants**

  Confirm one consistent adult identity, realistic anatomy, full clothing coverage, no midriff or workout clothing, natural freckles and hair texture, no sexualized pose, and no fake text.

- [ ] **Step 3: Correct one defect if needed**

  Make one targeted edit only if a required invariant fails, preserving all accepted identity and styling details. Re-inspect the corrected result.

- [ ] **Step 4: Persist the accepted asset and prompt**

  Copy the accepted image to `outputs/realreal-brand-models/02-american-active-wellness.png` and append the exact prompt and correction note to `PROMPTS.md`.

### Task 3: British Art and Culture Model Sheet

**Files:**
- Create: `outputs/realreal-brand-models/03-british-art-culture.png`
- Modify: `outputs/realreal-brand-models/PROMPTS.md`

**Interfaces:**
- Consumes: the same global visual system used by Tasks 1 and 2.
- Produces: one accepted British model identity sheet and its exact generation prompt.

- [ ] **Step 1: Generate the individual sheet**

  Use the same landscape multi-view structure. Specify a 29-year-old white British woman with a slim elegant realistic build, balanced facial features, intelligent composed gaze, chestnut-brown layered medium-length hair, a cream high-neck top, charcoal structured jacket, and tailored trousers. Use soft overcast gallery light and generous negative space.

- [ ] **Step 2: Inspect identity and safety invariants**

  Confirm a single consistent adult identity, realistic slim anatomy, fully clothed structured styling, natural chestnut hair texture, non-seductive expression and pose, and no fake text.

- [ ] **Step 3: Correct one defect if needed**

  Make one narrowly scoped correction when necessary and preserve all other accepted invariants. Re-inspect before acceptance.

- [ ] **Step 4: Persist the accepted asset and prompt**

  Copy the accepted image to `outputs/realreal-brand-models/03-british-art-culture.png` and append the exact prompt and correction note to `PROMPTS.md`.

### Task 4: Global Lifestyle Master Sheet

**Files:**
- Create: `outputs/realreal-brand-models/04-global-lifestyle-master.png`
- Modify: `outputs/realreal-brand-models/PROMPTS.md`

**Interfaces:**
- Consumes: the three accepted individual sheets as identity references.
- Produces: one lifestyle triptych containing exactly the three approved models.

- [ ] **Step 1: Generate the identity-referenced triptych**

  Supply the three individual sheets as references. Create one wide triptych: Korean Urban Minimalist in a stone-and-aluminum dressing space, American Active Wellness in a sunlit restrained botanical space, and British Art and Culture in an overcast gallery-like space. Keep all three fully clothed, eye-level, calm, attractive, and non-sexual. Show a composed headcare ritual moment without applying product, scalp-touching close-ups, product labels, clinical framing, or efficacy claims.

- [ ] **Step 2: Inspect cross-image identity consistency**

  Compare the triptych with all three reference sheets. Confirm the correct face, age, hair, outfit family, and lifestyle assignment for each model; exactly three people; no merged faces or duplicated person; no sexualized styling; cohesive Realreal palette.

- [ ] **Step 3: Correct one defect if needed**

  If identity or assignment drift occurs, make one targeted edit that references the three accepted sheets again and changes only the failed panel or attribute. Re-inspect the corrected image.

- [ ] **Step 4: Persist the accepted master and prompt**

  Copy the accepted master to `outputs/realreal-brand-models/04-global-lifestyle-master.png` and append the exact prompt and correction note to `PROMPTS.md`.

### Task 5: Final Output Verification

**Files:**
- Verify: `outputs/realreal-brand-models/01-korean-urban-minimalist.png`
- Verify: `outputs/realreal-brand-models/02-american-active-wellness.png`
- Verify: `outputs/realreal-brand-models/03-british-art-culture.png`
- Verify: `outputs/realreal-brand-models/04-global-lifestyle-master.png`
- Verify: `outputs/realreal-brand-models/PROMPTS.md`

**Interfaces:**
- Consumes: all accepted assets from Tasks 1–4.
- Produces: a complete reviewable deliverable set.

- [ ] **Step 1: Verify files and image metadata**

  Run `file outputs/realreal-brand-models/*.png` and confirm four readable PNG images. List the directory and confirm `PROMPTS.md` is present.

- [ ] **Step 2: Run a final visual pass**

  View all four images and verify adult age, identity consistency, slim realistic anatomy, non-sexual styling, natural skin and hair, palette cohesion, absence of fake text and watermarks, and separation of the three lifestyle concepts.

- [ ] **Step 3: Report deliverables**

  Return clickable absolute paths for the four images and `PROMPTS.md`, state that built-in image generation was used, and summarize any remaining visual limitations without claiming product efficacy.
