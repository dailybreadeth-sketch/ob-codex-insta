# Clean Git Checkpoint Design

## Goal

Create a clean Git starting point for the Codex Research Lab without rewriting shared remote history or allowing Codex to checkpoint any project registered as Antigravity-owned.

The final result is a new local branch, `codex/research-lab-refresh`, containing one checkpoint commit on top of `main`. The existing `codex/realreal-core-ssot` branch remains as a recovery branch until the user separately approves its removal.

## Current Problem

The current branch contains multiple commits beyond `main`. Those commits include obsolete Realreal, Instagram, generated image, and earlier vault-design work that has since been removed or superseded. The working tree also contains the completed Research Lab refresh as a large uncommitted change set.

Appending another cleanup commit would leave the obsolete intermediate history visible. Rewriting the current branch would require destructive history replacement and potentially a force-push. Neither outcome matches the requested clean and recoverable reset.

## Chosen Approach

Use the current branch only as a recovery source, then squash its final committed tree onto a new branch created from `main`.

1. Verify the current final filesystem state.
2. Commit the intended Codex-system changes on `codex/realreal-core-ssot`, excluding the Antigravity project and all ignored local state.
3. Create `codex/research-lab-refresh` from `main`.
4. Squash the recovery branch into the new branch.
5. Create one checkpoint commit representing the final Research Lab state.
6. Re-run every readiness check.
7. Leave `main`, the remote, and the recovery branch unchanged.

No force-push, reset, rebase, or branch deletion is part of this operation.

## Checkpoint Scope

### Included

- Codex and Antigravity runtime boundary code and tests.
- Project ownership registry and project-creation integration.
- Manual Codex-to-Claude handoff guidance and templates.
- Root guidance, hooks, policies, and workflows.
- Markdown link health checker.
- Approved deletion of obsolete projects, product knowledge, generated assets, migration work, and historical documents.
- Remaining Codex-owned Naver provisional notes and research output.
- The current boundary design, refresh plan, and this checkpoint design.

### Excluded

- Every project whose `projects/OWNERS.json` entry has `owner: antigravity`. The current example is `projects/naver_screen_agent/`, but exclusion is derived from ownership rather than a hard-coded path.
- Every unregistered project directory. Unregistered projects are no-touch and block checkpoint staging until they are registered.
- Root `.env` and every nested `.env`.
- Audit JSONL files.
- `.index/` caches and language/build caches.
- `.superpowers/`, `.worktrees/`, and local recovery packages under `backups/`.
- Git internal state other than normal branch, index, and commit operations required by this design.

The ownership registry remains included because it is Codex-owned system metadata and is the only source used to derive project checkpoint scope.

## Ownership-Derived Automatic Exclusion

Checkpoint staging must use the registry instead of a manually maintained ignore list.

The implementation adds deterministic checkpoint-scope helpers and CLI commands:

- `checkpoint_excluded_projects(vault_root, runtime)` returns every project owned by the other runtime.
- `validate_checkpoint_changes(vault_root, runtime, changes)` rejects foreign-owned and unsafe unregistered project changes.
- `vault.py checkpoint-stage --runtime codex` stages the shared Codex system and Codex-owned projects while adding Git exclusion pathspecs for every Antigravity-owned project.
- `vault.py checkpoint-check --runtime codex` validates the staged name/status list before a commit.

Before staging, the command compares actual directories under `projects/` with the registry. Any existing unregistered project aborts the operation. This makes registration mandatory and prevents a newly created Antigravity project from being accidentally captured before its ownership is known.

For the one-time cleanup, a staged deletion under a removed, unregistered legacy project may be accepted only when the project directory no longer exists. Additions or modifications under an unregistered project are always rejected.

After staging, validation fails if any staged path belongs to a project owned by the other runtime. The check reports only project and path names, never content. The same ownership validator is runtime-neutral: an Antigravity checkpoint may stage only a selected Antigravity-owned project and may not stage Codex-owned projects or shared root governance.

Adding another Antigravity project therefore requires only one registration command:

```sh
python3 system/scripts/vault.py register PROJECT_ID --owner antigravity
```

Every later Codex checkpoint excludes that project automatically.

## Safety Procedure

Before staging anything:

- Record the combined content hash for every existing Antigravity-owned project. The current registry contains only `projects/naver_screen_agent/`.
- Confirm root `.env` exists, has mode `0600`, is ignored, and contains only the expected key names without printing values.
- Confirm the index is initially empty.
- Run the full test suite, root Doctor, Markdown link checker, and `git diff --check`.

For the recovery-branch checkpoint:

- Stage the explicit intended change set through `vault.py checkpoint-stage --runtime codex`.
- Derive Git exclusion pathspecs from every `owner: antigravity` registry entry and verify all foreign-owned paths are absent from the staged name list.
- Abort if any existing project directory is unregistered.
- Verify no ignored secret, audit, cache, scratch, worktree, or backup path is staged.
- Scan the staged diff for the root secret values without printing them.
- Review the staged summary before committing.

For the clean branch:

- Switch only after the recovery-branch checkpoint succeeds.
- Create `codex/research-lab-refresh` directly from `main`.
- Use a squash merge of `codex/realreal-core-ssot`; do not merge its commit ancestry.
- Verify the squash index has the expected final tree and contains no change from any Antigravity-owned project.
- Create one commit named `chore(system): initialize Codex research lab`.

## Verification and Success Criteria

After the clean checkpoint commit:

- `git rev-list --count main..codex/research-lab-refresh` returns `1`.
- The new branch tree has no obsolete Realreal, Instagram, or `osdn-system` project paths.
- The staged and committed diff contains no path owned by Antigravity.
- The current operation does not add a tracked path under `projects/naver_screen_agent/`.
- Every Antigravity-owned project hash matches its pre-operation hash.
- Root `.env` remains ignored with mode `0600` and no secret value appears in the committed diff.
- All system tests pass.
- Root Doctor returns success.
- Markdown link checking returns success.
- `git diff --check` returns success.
- The only expected visible untracked project is currently `projects/naver_screen_agent/`, awaiting an Antigravity-owned checkpoint. Future registered Antigravity projects follow the same automatic exclusion rule.

## Failure and Rollback

Stop immediately if any preflight, staged-scope, secret, test, Doctor, link, or hash check fails.

The current branch is never rewritten or deleted. If creating or verifying the clean branch fails, switch back to `codex/realreal-core-ssot` and delete only the newly created local branch after confirming that no unique work exists there. Because `main` and the remote remain untouched, the recovery branch is sufficient to reconstruct the operation.

## Deferred Decisions

This operation does not merge into `main`, push, create a pull request, delete the recovery branch, or checkpoint any Antigravity-owned project. Each requires a later explicit user decision or an Antigravity-owned workflow.
