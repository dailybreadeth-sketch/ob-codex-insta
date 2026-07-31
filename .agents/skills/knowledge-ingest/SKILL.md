---
name: knowledge-ingest
description: Turn files dropped in the shared inbox into sourced global or project atomic notes.
---

# Knowledge ingest

Process files in `inbox/raw/` without changing or deleting the originals.

1. List the new files and read only what is needed to understand each one.
2. Use `vault-search` to find related SSOT and notes before creating anything.
3. Route reusable knowledge to `wiki/notes/` and project-specific knowledge to `projects/<id>/notes/`.
4. Split content so one note contains one claim, concept, decision, procedure, or entity.
5. Name notes `<type>--<english-kebab-topic>.md`; write the title and body in Korean by default.
6. Link every note to its original source path. Enrich an existing note when the meaning matches; do not create a duplicate.
7. When sources conflict, keep both sources, mark the note `disputed`, and report the conflict.
8. Never create or modify SSOT directly. Show the candidate source, target, and diff, then use `note-promote` only after the user says `승인`.
9. Finish with a short list of created, updated, disputed, quarantined, and SSOT-candidate paths.

If a file cannot be read, leave it in `inbox/raw/` and write only a short reason under `inbox/quarantine/`.
