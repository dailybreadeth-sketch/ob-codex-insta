---
name: vault-doctor
description: Validate vault and project health before a checkpoint.
---

Run `python3 "$(git rev-parse --show-toplevel)/system/scripts/vault.py" doctor --project <id>` and do not commit while any failure remains.
