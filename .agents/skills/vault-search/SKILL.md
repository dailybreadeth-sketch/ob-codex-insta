---
name: vault-search
description: Use when searching project references or provisional Codex knowledge without reading whole folders.
---

Search in this order and stop when the evidence is sufficient:

1. Final read-only references linked by the current `PROJECT.md`
2. Current project `notes/`
3. `wiki/notes/`
4. Relevant `sources/`

Search other projects only when the user explicitly asks. Return the main reference, note, and source paths used.
