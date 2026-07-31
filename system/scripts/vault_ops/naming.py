"""Atomic note naming and target-path validation."""

from pathlib import Path
import re

from .project import validate_project_id


ATOMIC_TYPES = frozenset({"concept", "claim", "decision", "procedure", "entity"})
ATOMIC_STATUSES = frozenset({"draft", "verified", "disputed", "archived"})
ATOMIC_NAME = re.compile(
    r"^(concept|claim|decision|procedure|entity)--[a-z0-9]+(?:-[a-z0-9]+)*(?:--[a-f0-9]{8})?\.md$"
)


def validate_atomic_filename(filename: str) -> None:
    if not ATOMIC_NAME.fullmatch(filename):
        raise ValueError("atomic filename must use a valid atomic type and kebab-case name")


def validate_scope(vault_root: Path, scope: str) -> None:
    if scope == "global":
        return
    if not scope.startswith("project:"):
        raise ValueError("scope must be global or project:<project-id>")
    project_id = scope.removeprefix("project:")
    validate_project_id(project_id)
    if not (vault_root / "projects" / project_id).is_dir():
        raise ValueError("project scope must reference an existing project")


def resolve_note_target(vault_root: Path, scope: str, filename: str) -> Path:
    validate_atomic_filename(filename)
    if scope == "global":
        return vault_root / "wiki" / "notes" / filename
    validate_scope(vault_root, scope)
    project_id = scope.removeprefix("project:")
    return vault_root / "projects" / project_id / "notes" / filename
