from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import subprocess
from typing import Sequence

from .ownership import load_owners


RUNTIMES = {"codex", "antigravity"}


@dataclass(frozen=True)
class StagedChange:
    status: str
    paths: tuple[PurePosixPath, ...]


def _runtime(runtime: str) -> str:
    if runtime not in RUNTIMES:
        raise ValueError("runtime must be codex or antigravity")
    return runtime


def checkpoint_excluded_projects(vault_root: Path, runtime: str) -> tuple[str, ...]:
    runtime = _runtime(runtime)
    return tuple(sorted(
        project_id
        for project_id, ownership in load_owners(vault_root).items()
        if ownership.owner != runtime
    ))


def unregistered_project_directories(vault_root: Path) -> tuple[str, ...]:
    owners = load_owners(vault_root)
    projects = vault_root / "projects"
    return tuple(sorted(
        path.name
        for path in projects.iterdir()
        if path.is_dir() and path.name not in owners
    ))


def validate_checkpoint_changes(
    vault_root: Path,
    runtime: str,
    changes: Sequence[StagedChange],
) -> tuple[str, ...]:
    runtime = _runtime(runtime)
    owners = load_owners(vault_root)
    errors: list[str] = []

    for change in changes:
        for path_index, path in enumerate(change.paths):
            parts = path.parts
            if len(parts) >= 2 and parts[0] == "projects":
                project_id = parts[1]
                if project_id == "OWNERS.json":
                    if runtime != "codex":
                        errors.append(
                            f"shared root governance is codex-owned: {path}"
                        )
                    continue
                ownership = owners.get(project_id)
                if ownership is not None:
                    if ownership.owner != runtime:
                        errors.append(
                            f"project is {ownership.owner}-owned: {project_id}"
                        )
                    continue
                is_legacy_removal = change.status == "D" or (
                    change.status == "R" and path_index == 0
                )
                if is_legacy_removal and not (vault_root / "projects" / project_id).exists():
                    continue
                errors.append(f"unregistered project is no-touch: {project_id}")
            elif runtime != "codex":
                errors.append(f"shared root governance is codex-owned: {path}")

    return tuple(errors)


def _git(vault_root: Path, arguments: list[str], *, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    result = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", *arguments],
        cwd=vault_root,
        capture_output=True,
    )
    if check and result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(message or f"git command failed: {' '.join(arguments)}")
    return result


def read_staged_changes(vault_root: Path) -> tuple[StagedChange, ...]:
    output = _git(vault_root, ["diff", "--cached", "--name-status", "-z"]).stdout
    fields = output.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    changes: list[StagedChange] = []
    index = 0
    while index < len(fields):
        status = fields[index].decode("ascii", errors="replace")
        index += 1
        path_count = 2 if status.startswith(("R", "C")) else 1
        if index + path_count > len(fields):
            raise ValueError("invalid staged Git change list")
        paths = tuple(
            PurePosixPath(fields[index + offset].decode("utf-8", errors="surrogateescape"))
            for offset in range(path_count)
        )
        index += path_count
        changes.append(StagedChange(status=status[0], paths=paths))
    return tuple(changes)


def stage_checkpoint(
    vault_root: Path,
    runtime: str,
    project_id: str | None = None,
) -> tuple[StagedChange, ...]:
    runtime = _runtime(runtime)
    if _git(vault_root, ["diff", "--cached", "--quiet"], check=False).returncode != 0:
        raise ValueError("Git index is not empty")
    unregistered = unregistered_project_directories(vault_root)
    if unregistered:
        raise ValueError("unregistered project directories: " + ", ".join(unregistered))

    owners = load_owners(vault_root)
    if runtime == "codex":
        if project_id is not None:
            raise ValueError("codex checkpoint stages the shared vault; omit --project")
        arguments = ["add", "-A", "--", "."]
        for excluded in checkpoint_excluded_projects(vault_root, runtime):
            arguments.append(f":(exclude)projects/{excluded}/**")
        _git(vault_root, arguments)
    else:
        ownership = owners.get(project_id or "")
        if ownership is None or ownership.owner != runtime:
            raise ValueError("antigravity requires an antigravity-owned --project")
        _git(vault_root, ["add", "-A", "--", f"projects/{project_id}"])

    changes = read_staged_changes(vault_root)
    errors = validate_checkpoint_changes(vault_root, runtime, changes)
    if errors:
        raise ValueError("; ".join(errors))
    return changes
