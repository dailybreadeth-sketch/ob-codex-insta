---
name: knowledge-ingest
description: Use when the user invokes /drop or asks to review files placed in wiki/inbox/drop as provisional Codex research.
---

# Knowledge ingest

Process files in `wiki/inbox/drop/` without changing or deleting the originals.

1. List the new files and read only what is needed to understand each one.
2. Use `vault-search` to find related SSOT and notes before creating anything.
3. Route reusable provisional knowledge to `wiki/notes/` and Codex-project knowledge to its `notes/`.
4. Split content so one note contains one claim, concept, decision, procedure, or entity.
5. Name notes `<type>--<english-kebab-topic>.md`; write the title and body in Korean by default.
6. Link every note to its original source path. Enrich an existing note when the meaning matches; do not create a duplicate.
7. When sources conflict, keep both sources, mark the note `disputed`, and report the conflict.
8. Never create or modify final SSOT. When requested, write a handoff candidate under `outputs/promotion-candidates/` with conclusion, evidence, limits, sources, and a Claude handoff note.
9. Finish with a short list of created, updated, disputed, quarantined, and handoff-candidate paths.

If a file cannot be read, leave it in `wiki/inbox/drop/` and write only a short reason under `wiki/inbox/quarantine/`.
