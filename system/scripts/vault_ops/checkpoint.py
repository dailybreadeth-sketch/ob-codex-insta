"""Atomic single-writer lease for Git state-changing commands."""

import json
from pathlib import Path
import shlex


GIT_WRITES = {"add", "branch", "checkout", "commit", "merge", "push", "rebase", "reset", "restore", "switch"}


def is_git_write(command: str) -> bool:
    try:
        tokens = shlex.split(command)
    except ValueError:
        return False
    return bool(tokens) and Path(tokens[0]).name == "git" and any(
        token in GIT_WRITES for token in tokens[1:]
    )


def _git_directory(vault_root: Path) -> Path:
    marker = vault_root / ".git"
    if marker.is_dir():
        return marker
    if marker.is_file():
        line = marker.read_text(encoding="utf-8").strip()
        if not line.startswith("gitdir: "):
            raise ValueError("invalid .git file")
        path = Path(line.removeprefix("gitdir: "))
        return path if path.is_absolute() else (vault_root / path).resolve()
    raise ValueError("missing .git directory")


def _lock_path(vault_root: Path) -> Path:
    return _git_directory(vault_root) / "osdn-checkpoint.lock"


def acquire_checkpoint(vault_root: Path, runtime: str, session_id: str) -> str | None:
    lock = _lock_path(vault_root)
    try:
        lock.mkdir()
    except FileExistsError:
        owner_path = lock / "owner.json"
        if not owner_path.exists():
            return "Git checkpoint is locked by another runtime"
        owner = json.loads(owner_path.read_text(encoding="utf-8"))
        if owner.get("runtime") == runtime and owner.get("session_id") == session_id:
            return None
        return f"Git checkpoint is locked by {owner.get('runtime', 'another runtime')}"
    (lock / "owner.json").write_text(
        json.dumps({"runtime": runtime, "session_id": session_id}, separators=(",", ":")),
        encoding="utf-8",
    )
    return None


def release_checkpoint(vault_root: Path, runtime: str, session_id: str) -> None:
    lock = _lock_path(vault_root)
    owner_path = lock / "owner.json"
    if not owner_path.exists():
        return
    owner = json.loads(owner_path.read_text(encoding="utf-8"))
    if owner.get("runtime") != runtime or owner.get("session_id") != session_id:
        return
    owner_path.unlink()
    lock.rmdir()
