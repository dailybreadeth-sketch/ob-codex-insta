"""Explicit single-writer ownership for project directories."""

from dataclasses import dataclass
import json
from pathlib import Path
import re


OWNER_NAMES = {"codex", "antigravity"}
PROJECT_DIRECTORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


@dataclass(frozen=True)
class Ownership:
    project_id: str
    owner: str
    other_runtime_policy: str


def _registry_path(vault_root: Path) -> Path:
    return vault_root / "projects" / "OWNERS.json"


def _validate_project_directory(project_id: str) -> None:
    if not PROJECT_DIRECTORY.fullmatch(project_id) or project_id in {".", ".."}:
        raise ValueError("project id must be a safe directory name")


def load_owners(vault_root: Path) -> dict[str, Ownership]:
    path = _registry_path(vault_root)
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid ownership registry: {error.msg}") from error
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("ownership registry version must be 1")
    projects = data.get("projects")
    if not isinstance(projects, dict):
        raise ValueError("ownership registry projects must be an object")
    owners: dict[str, Ownership] = {}
    for project_id, item in projects.items():
        if not isinstance(project_id, str):
            raise ValueError("ownership project id must be a string")
        _validate_project_directory(project_id)
        if not isinstance(item, dict):
            raise ValueError(f"ownership entry must be an object: {project_id}")
        owner = item.get("owner")
        policy = item.get("other_runtime_policy")
        if owner not in OWNER_NAMES:
            raise ValueError("owner must be codex or antigravity")
        if policy != "no-touch":
            raise ValueError("other_runtime_policy must be no-touch")
        owners[project_id] = Ownership(project_id, owner, policy)
    return owners


def register_owner(vault_root: Path, project_id: str, owner: str) -> Path:
    _validate_project_directory(project_id)
    if owner not in OWNER_NAMES:
        raise ValueError("owner must be codex or antigravity")
    owners = load_owners(vault_root)
    if project_id in owners:
        raise ValueError(f"project is already registered: {project_id}")
    owners[project_id] = Ownership(project_id, owner, "no-touch")
    data = {
        "version": 1,
        "projects": {
            item.project_id: {
                "owner": item.owner,
                "other_runtime_policy": item.other_runtime_policy,
            }
            for item in sorted(owners.values(), key=lambda value: value.project_id)
        },
    }
    path = _registry_path(vault_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)
    return path


def owner_for_target(vault_root: Path, target: Path) -> Ownership | None:
    try:
        relative = target.resolve().relative_to(vault_root.resolve())
    except ValueError:
        return None
    if len(relative.parts) < 2 or relative.parts[0] != "projects":
        return None
    return load_owners(vault_root).get(relative.parts[1])
