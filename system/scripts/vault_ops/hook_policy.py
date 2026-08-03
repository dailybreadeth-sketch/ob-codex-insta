"""Runtime-neutral protected-path policy for agent hooks."""

from pathlib import PurePosixPath
from pathlib import Path
import re
import shlex

from .ownership import load_owners, owner_for_target


PATCH_PATH = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.M)
WRITE_MARKERS = (
    ">",
    "mv ",
    "rm ",
    "cp ",
    "mkdir ",
    "touch ",
    "tee ",
    "sed -i",
    "git add",
    "git commit",
    "git push",
    "write_text(",
    "write_bytes(",
)
PROTECTED_PARTS = {"ssot", "system", ".codex", ".git"}
PROTECTED_NAMES = {"AGENTS.md", "PROJECT.md", ".env"}
PROTECTED_COMMAND_PATH = re.compile(
    r"(^|[\s\"'=])(?:\./)?(?:ssot|system|\.codex|\.git)/|"
    r"/(?:ssot|system|\.codex|\.git)/|"
    r"(^|[\s/\"'=])(?:AGENTS\.md|PROJECT\.md|\.env)(?=$|[\s/\"'])"
)
SHELL_CONTROL = re.compile(r"[\r\n;&]|\|\||(?<!\|)\|(?!\|)|`|\$\(")
FIND_MUTATORS = {
    "-delete",
    "-exec",
    "-execdir",
    "-ok",
    "-okdir",
    "-fls",
    "-fprint",
    "-fprint0",
    "-fprintf",
}
PROJECT_REFERENCE = re.compile(r"(?:^|[\s/\"'=])projects/([A-Za-z0-9][A-Za-z0-9._-]*)")


def extract_patch_targets(command: str) -> list[str]:
    return [PurePosixPath(path).as_posix() for path in PATCH_PATH.findall(command)]


def is_protected_path(path: str) -> bool:
    parts = PurePosixPath(path.replace("\\", "/")).parts
    return bool(set(parts) & PROTECTED_PARTS) or bool(set(parts) & PROTECTED_NAMES)


def runtime_write_denial(
    vault_root: Path,
    runtime: str,
    target: Path,
) -> str | None:
    if runtime not in {"codex", "antigravity"}:
        raise ValueError("runtime must be codex or antigravity")
    registry = vault_root / "projects" / "OWNERS.json"
    if not registry.exists():
        return None
    try:
        relative = target.resolve().relative_to(vault_root.resolve())
    except ValueError:
        return None
    if len(relative.parts) < 2 or relative.parts[0] != "projects":
        return None
    if relative.parts[1] == "OWNERS.json":
        return None if runtime == "codex" else "project ownership registry is codex-owned"
    ownership = owner_for_target(vault_root, target)
    if ownership is None:
        return f"unregistered project is no-touch: {relative.parts[1]}"
    if ownership.owner != runtime:
        return f"project is {ownership.owner}-owned: {ownership.project_id}"
    return None


def command_project_ids(command: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(PROJECT_REFERENCE.findall(command)))


def _tokens(command: str) -> list[str]:
    if SHELL_CONTROL.search(command):
        return []
    try:
        return shlex.split(command)
    except ValueError:
        return []


def _vault_subcommand(tokens: list[str]) -> str | None:
    if len(tokens) < 3:
        return None
    if not PurePosixPath(tokens[0]).name.startswith("python"):
        return None
    if not tokens[1].endswith("system/scripts/vault.py"):
        return None
    return tokens[2]


def vault_subcommand(command: str) -> str | None:
    tokens = _tokens(command)
    return _vault_subcommand(tokens) if tokens else None


def command_is_read_only(command: str) -> bool:
    tokens = _tokens(command)
    if not tokens:
        return False
    executable = PurePosixPath(tokens[0]).name
    if executable in {"rg", "grep", "ls", "head", "tail", "wc", "pwd", "stat", "cat", "test"}:
        return True
    if executable == "find":
        return not any(
            token in FIND_MUTATORS or any(token.startswith(f"{item}=") for item in FIND_MUTATORS)
            for token in tokens[1:]
        )
    if executable == "sed":
        return "-n" in tokens and not any(token.startswith("-i") for token in tokens)
    if executable == "git" and len(tokens) > 1:
        if any(token == "--output" or token.startswith("--output=") for token in tokens):
            return False
        if tokens[1] in {"status", "diff", "show", "log"}:
            return True
        return tokens[1:3] == ["branch", "--show-current"]
    if executable.startswith("python"):
        if tokens[1:3] == ["-m", "unittest"]:
            return True
        if tokens[1:3] == ["-m", "json.tool"]:
            return len(tokens) <= 4
        return _vault_subcommand(tokens) in {"doctor", "links", "search", "project-check", "checkpoint-check"}
    return False


def command_is_write(command: str) -> bool:
    if any(marker in command for marker in WRITE_MARKERS):
        return True
    tokens = _tokens(command)
    if not tokens:
        return True
    if any(token.endswith("system/scripts/vault.py") for token in tokens):
        return any(subcommand in tokens for subcommand in {"new", "register", "checkpoint-stage"})
    return not command_is_read_only(command)


def command_mentions_protected_path(command: str) -> bool:
    if PROTECTED_COMMAND_PATH.search(command):
        return True
    return any(is_protected_path(token) for token in _tokens(command))


def command_mentions_protected_write(command: str) -> bool:
    if not command_mentions_protected_path(command):
        return False
    tokens = _tokens(command)
    if not tokens:
        return True
    if command_is_read_only(command):
        return False
    if _vault_subcommand(tokens) in {"new", "register"}:
        return False
    return True
