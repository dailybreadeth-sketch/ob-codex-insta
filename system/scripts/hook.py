"""Codex Hook adapter for protected writes and minimal auditing."""
from datetime import datetime
import json
from pathlib import Path, PurePosixPath
import re
import sys
try:
    from .vault_ops.audit import AuditEvent, append_event, ensure_audit_ready
except ImportError:
    from vault_ops.audit import AuditEvent, append_event, ensure_audit_ready

PATCH_PATH = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.M)
WRITE_MARKERS = (">", "mv ", "rm ", "cp ", "mkdir ", "git commit", "git add")
PROTECTED_COMMAND_PATH = re.compile(
    r"(^|[\s\"'])(?:\./)?(?:ssot|system|\.codex)/|"
    r"(^|[\s\"'])(?:AGENTS\.md|PROJECT\.md)(?=$|[\s\"'])"
)

def deny(reason: str) -> dict[str, object]:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}

def _targets(command: str) -> list[str]: return [PurePosixPath(path).as_posix() for path in PATCH_PATH.findall(command)]

def _protected(path: str) -> bool:
    parts=PurePosixPath(path).parts
    return bool(set(parts) & {"ssot", "system", ".codex"}) or path in {"AGENTS.md", "PROJECT.md"}

def find_vault_root(cwd: str) -> Path:
    path=Path(cwd).resolve()
    return next(parent for parent in (path, *path.parents) if (parent / ".git").exists() or (parent / "projects").exists())

def pre_tool_use(payload: dict[str, object]) -> dict[str, object]:
    command=str((payload.get("tool_input") or {}).get("command", ""))
    targets=_targets(command)
    if any(_protected(path) for path in targets): return deny("protected vault path requires explicit approval flow")
    bash_write = payload.get("tool_name") == "Bash" and any(
        marker in command for marker in WRITE_MARKERS
    )
    if bash_write and PROTECTED_COMMAND_PATH.search(command):
        return deny("protected vault path requires explicit approval flow")
    if payload.get("tool_name") == "apply_patch" or bash_write:
        try: ensure_audit_ready(find_vault_root(str(payload["cwd"])), Path(str(payload["cwd"])))
        except OSError as error: return deny(f"audit unavailable: {error}")
    return {}

def post_tool_use(payload: dict[str, object]) -> AuditEvent | None:
    command = str((payload.get("tool_input") or {}).get("command", ""))
    if payload.get("tool_name") == "Bash" and not any(
        marker in command for marker in WRITE_MARKERS
    ):
        return None
    targets=",".join(_targets(str((payload.get("tool_input") or {}).get("command", ""))))
    action = "file.write" if payload.get("tool_name") == "apply_patch" else "command.write"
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
    append_event(vault_root, Path(str(payload["cwd"])), event)
    print("{}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
