"""Codex Hook adapter for protected writes and minimal auditing."""
from datetime import datetime
import json
from pathlib import Path
import sys
try:
    from .vault_ops.audit import AuditEvent, append_event, ensure_audit_ready
    from .vault_ops.checkpoint import acquire_checkpoint, is_git_write, release_checkpoint
    from .vault_ops.hook_policy import (
        command_project_ids,
        command_is_write,
        command_mentions_protected_write,
        extract_patch_targets,
        is_protected_path,
        runtime_write_denial,
    )
except ImportError:
    from vault_ops.audit import AuditEvent, append_event, ensure_audit_ready
    from vault_ops.checkpoint import acquire_checkpoint, is_git_write, release_checkpoint
    from vault_ops.hook_policy import (
        command_project_ids,
        command_is_write,
        command_mentions_protected_write,
        extract_patch_targets,
        is_protected_path,
        runtime_write_denial,
    )

def deny(reason: str) -> dict[str, object]:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}

def _targets(command: str) -> list[str]: return extract_patch_targets(command)

def _protected(path: str) -> bool: return is_protected_path(path)

def _resolved_target(cwd: Path, target: str) -> Path:
    path = Path(target).expanduser()
    return path.resolve() if path.is_absolute() else (cwd / path).resolve()

def find_vault_root(cwd: str) -> Path:
    path=Path(cwd).resolve()
    return next(parent for parent in (path, *path.parents) if (parent / ".git").exists() or (parent / "projects").exists())

def pre_tool_use(payload: dict[str, object]) -> dict[str, object]:
    command=str((payload.get("tool_input") or {}).get("command", ""))
    targets=_targets(command)
    if any(_protected(path) for path in targets): return deny("protected vault path requires explicit approval flow")
    bash_write = payload.get("tool_name") == "Bash" and command_is_write(command)
    if payload.get("tool_name") == "Bash" and command_mentions_protected_write(command):
        return deny("protected vault path requires explicit approval flow")
    cwd = Path(str(payload["cwd"]))
    vault_root = find_vault_root(str(cwd))
    session_id = str(payload.get("session_id") or "default")
    for target in targets:
        reason = runtime_write_denial(vault_root, "codex", _resolved_target(cwd, target))
        if reason:
            return deny(reason)
    if bash_write:
        reason = runtime_write_denial(vault_root, "codex", cwd)
        if reason:
            return deny(reason)
        for project_id in command_project_ids(command):
            reason = runtime_write_denial(
                vault_root,
                "codex",
                vault_root / "projects" / project_id,
            )
            if reason:
                return deny(reason)
    if payload.get("tool_name") == "apply_patch" or bash_write:
        try: ensure_audit_ready(vault_root, cwd, "codex", session_id)
        except OSError as error: return deny(f"audit unavailable: {error}")
    if payload.get("tool_name") == "Bash" and is_git_write(command):
        reason = acquire_checkpoint(vault_root, "codex", session_id)
        if reason:
            return deny(reason)
    return {}

def post_tool_use(payload: dict[str, object]) -> AuditEvent | None:
    command = str((payload.get("tool_input") or {}).get("command", ""))
    if payload.get("tool_name") == "Bash" and not command_is_write(command):
        return None
    targets=",".join(_targets(str((payload.get("tool_input") or {}).get("command", ""))))
    action = "file.write" if payload.get("tool_name") == "apply_patch" else "command.write"
    if payload.get("tool_name") == "Bash" and is_git_write(command):
        release_checkpoint(
            find_vault_root(str(payload["cwd"])),
            "codex",
            str(payload.get("session_id") or "default"),
        )
    return AuditEvent(datetime.now().astimezone().isoformat(), Path(str(payload["cwd"])).name, action, f"{payload.get('tool_name')} success {targets}", "success", target=targets)


def main(arguments: list[str]) -> int:
    if len(arguments) != 1 or arguments[0] not in {"pre", "post"}:
        print("usage: hook.py <pre|post>", file=sys.stderr)
        return 2
    payload = json.load(sys.stdin)
    if arguments[0] == "pre":
        print(json.dumps(pre_tool_use(payload), ensure_ascii=False))
        return 0
    event = post_tool_use(payload)
    if event is None:
        print("{}")
        return 0
    vault_root = find_vault_root(str(payload["cwd"]))
    append_event(
        vault_root,
        Path(str(payload["cwd"])),
        event,
        "codex",
        str(payload.get("session_id") or "default"),
    )
    print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
