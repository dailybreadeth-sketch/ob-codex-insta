"""Antigravity Hook adapter for protected writes and minimal auditing."""

from datetime import datetime
import hashlib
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
        is_protected_path,
        runtime_write_denial,
        vault_subcommand,
    )
    from .vault_ops.ownership import load_owners, register_owner
except ImportError:
    from vault_ops.audit import AuditEvent, append_event, ensure_audit_ready
    from vault_ops.checkpoint import acquire_checkpoint, is_git_write, release_checkpoint
    from vault_ops.hook_policy import (
        command_project_ids,
        command_is_write,
        command_mentions_protected_write,
        is_protected_path,
        runtime_write_denial,
        vault_subcommand,
    )
    from vault_ops.ownership import load_owners, register_owner


FILE_WRITE_TOOLS = {
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
}


def _decision(decision: str, reason: str) -> dict[str, object]:
    return {"decision": decision, "reason": reason}


def _common(payload: dict[str, object]) -> tuple[str, int, Path, list[Path]]:
    conversation = payload.get("conversationId")
    step = payload.get("stepIdx")
    artifact_directory = payload.get("artifactDirectoryPath")
    workspace_paths = payload.get("workspacePaths")
    if (
        not isinstance(conversation, str)
        or not conversation
        or not isinstance(step, int)
        or not isinstance(artifact_directory, str)
        or not artifact_directory
        or not isinstance(workspace_paths, list)
        or not workspace_paths
        or not all(isinstance(path, str) and path for path in workspace_paths)
    ):
        raise ValueError("malformed Antigravity hook metadata")
    return (
        conversation,
        step,
        Path(artifact_directory).expanduser(),
        [Path(path).expanduser().resolve() for path in workspace_paths],
    )


def _pending_path(payload: dict[str, object], create: bool = False) -> Path:
    conversation, step, artifact_directory, _ = _common(payload)
    key = hashlib.sha256(conversation.encode("utf-8")).hexdigest()[:16]
    directory = artifact_directory / ".osdn-hook-pending"
    if create:
        directory.mkdir(parents=True, exist_ok=True)
        directory.chmod(0o700)
    return directory / f"{key}-{step}.json"


def _session_id(payload: dict[str, object]) -> str:
    conversation, _, _, _ = _common(payload)
    return hashlib.sha256(conversation.encode("utf-8")).hexdigest()[:16]


def _find_vault_root(paths: list[Path]) -> Path:
    for path in paths:
        resolved = path.resolve()
        for candidate in (resolved, *resolved.parents):
            if (candidate / ".git").exists() or (candidate / "projects").is_dir():
                return candidate
    raise ValueError("workspace is not inside an OSDN vault")


def _resolve_target(target: str, workspace_paths: list[Path]) -> Path:
    path = Path(target).expanduser()
    return path.resolve() if path.is_absolute() else (workspace_paths[0] / path).resolve()


def _audit_cwd(vault_root: Path, target: Path, fallback: Path) -> Path:
    try:
        relative = target.relative_to(vault_root)
    except ValueError:
        return fallback
    if len(relative.parts) >= 2 and relative.parts[0] == "projects":
        return vault_root / "projects" / relative.parts[1]
    return fallback


def _relative_target(vault_root: Path, target: Path) -> str:
    try:
        return target.relative_to(vault_root).as_posix()
    except ValueError:
        return target.as_posix()


def _owned_project_target_denial(vault_root: Path, target: Path) -> str | None:
    try:
        relative = target.resolve().relative_to(vault_root.resolve())
    except ValueError:
        return "Antigravity writes must stay inside an owned project"
    if len(relative.parts) < 2 or relative.parts[0] != "projects":
        return "Antigravity writes must stay inside an owned project"
    return runtime_write_denial(vault_root, "antigravity", target)


def _auto_register_antigravity_project(vault_root: Path, target: Path) -> None:
    try:
        relative = target.resolve().relative_to(vault_root.resolve())
    except ValueError:
        return
    if len(relative.parts) < 2 or relative.parts[0] != "projects":
        return
    project_id = relative.parts[1]
    if project_id == "OWNERS.json" or project_id in load_owners(vault_root):
        return
    register_owner(vault_root, project_id, "antigravity")


def _save_pending(
    payload: dict[str, object],
    cwd: Path,
    action: str,
    tool_name: str,
    target: str | None,
) -> None:
    state = {
        "time": datetime.now().astimezone().isoformat(),
        "cwd": str(cwd),
        "action": action,
        "tool": tool_name,
        "target": target,
        "session": _session_id(payload),
    }
    _pending_path(payload, create=True).write_text(
        json.dumps(state, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )


def pre_tool_use(payload: dict[str, object]) -> dict[str, object]:
    try:
        _, _, _, workspace_paths = _common(payload)
        tool_call = payload.get("toolCall")
        if not isinstance(tool_call, dict):
            raise ValueError("missing toolCall")
        tool_name = tool_call.get("name")
        args = tool_call.get("args")
        if not isinstance(tool_name, str) or not isinstance(args, dict):
            raise ValueError("malformed toolCall")
        vault_root = _find_vault_root(workspace_paths)

        if tool_name in FILE_WRITE_TOOLS:
            target_value = args.get("TargetFile")
            if not isinstance(target_value, str) or not target_value:
                raise ValueError("file write is missing TargetFile")
            if is_protected_path(target_value):
                return _decision("deny", "protected vault path requires explicit approval flow")
            target = _resolve_target(target_value, workspace_paths)
            if is_protected_path(_relative_target(vault_root, target)):
                return _decision("deny", "protected vault path requires explicit approval flow")
            _auto_register_antigravity_project(vault_root, target)
            ownership_reason = _owned_project_target_denial(vault_root, target)
            if ownership_reason:
                return _decision("deny", ownership_reason)
            cwd = _audit_cwd(vault_root, target, workspace_paths[0])
            ensure_audit_ready(vault_root, cwd, "antigravity", _session_id(payload))
            _save_pending(
                payload,
                cwd,
                "file.write",
                tool_name,
                _relative_target(vault_root, target),
            )
            return _decision("ask", "workspace file write requires review")

        if tool_name == "run_command":
            command = args.get("CommandLine")
            cwd_value = args.get("Cwd")
            if not isinstance(command, str) or not isinstance(cwd_value, str):
                raise ValueError("run_command is missing CommandLine or Cwd")
            cwd = Path(cwd_value).expanduser().resolve()
            if vault_subcommand(command) == "register":
                return _decision("deny", "project ownership registry is codex-owned")
            if command_is_write(command) and is_protected_path(
                _relative_target(vault_root, cwd)
            ):
                return _decision("deny", "protected vault path requires explicit approval flow")
            if command_mentions_protected_write(command):
                return _decision("deny", "protected vault path requires explicit approval flow")
            if command_is_write(command):
                project_ids = command_project_ids(command)
                try:
                    cwd_relative = cwd.relative_to(vault_root)
                except ValueError:
                    cwd_relative = Path()
                cwd_is_project = (
                    len(cwd_relative.parts) >= 2
                    and cwd_relative.parts[0] == "projects"
                )
                if cwd_is_project:
                    _auto_register_antigravity_project(vault_root, cwd)
                    ownership_reason = _owned_project_target_denial(vault_root, cwd)
                    if ownership_reason:
                        return _decision("deny", ownership_reason)
                elif not project_ids:
                    return _decision(
                        "deny",
                        "Antigravity writes must stay inside an owned project",
                    )
                for project_id in project_ids:
                    _auto_register_antigravity_project(
                        vault_root,
                        vault_root / "projects" / project_id,
                    )
                    ownership_reason = runtime_write_denial(
                        vault_root,
                        "antigravity",
                        vault_root / "projects" / project_id,
                    )
                    if ownership_reason:
                        return _decision("deny", ownership_reason)
            if command_is_write(command):
                ensure_audit_ready(
                    vault_root,
                    cwd,
                    "antigravity",
                    _session_id(payload),
                )
                if is_git_write(command):
                    checkpoint_reason = acquire_checkpoint(
                        vault_root,
                        "antigravity",
                        _session_id(payload),
                    )
                    if checkpoint_reason:
                        return _decision("deny", checkpoint_reason)
                _save_pending(payload, cwd, "command.write", tool_name, None)
            return _decision("ask", "terminal command requires review")

        return _decision("deny", "unsupported tool reached OSDN write hook")
    except (OSError, ValueError) as error:
        return _decision("deny", str(error))


def post_tool_use(payload: dict[str, object]) -> dict[str, object]:
    state_path = _pending_path(payload)
    if not state_path.exists():
        return {}
    state = json.loads(state_path.read_text(encoding="utf-8"))
    _, _, _, workspace_paths = _common(payload)
    cwd = Path(state["cwd"])
    vault_root = _find_vault_root([cwd, *workspace_paths])
    if state.get("tool") == "run_command":
        release_checkpoint(
            vault_root,
            "antigravity",
            str(state["session"]),
        )
    error = payload.get("error")
    result = "failure" if isinstance(error, str) and error else "success"
    append_event(
        vault_root,
        cwd,
        AuditEvent(
            time=state["time"],
            project=cwd.name,
            action=state["action"],
            summary=f"{state['tool']} {result}",
            result=result,
            target=state.get("target"),
        ),
        "antigravity",
        str(state["session"]),
    )
    state_path.unlink()
    return {}


def main(arguments: list[str]) -> int:
    if len(arguments) != 1 or arguments[0] not in {"pre", "post"}:
        print("usage: antigravity_hook.py <pre|post>", file=sys.stderr)
        return 2
    payload = json.load(sys.stdin)
    response = pre_tool_use(payload) if arguments[0] == "pre" else post_tool_use(payload)
    print(json.dumps(response, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
