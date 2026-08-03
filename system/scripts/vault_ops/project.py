"""Project capsule creation."""

from datetime import date
from pathlib import Path
import re
import shutil

from .ownership import load_owners, register_owner


PROJECT_ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


def validate_project_id(project_id: str) -> None:
    if not PROJECT_ID_RE.fullmatch(project_id):
        raise ValueError("project id must use lowercase letters, digits, and single hyphens")


def create_project(
    vault_root: Path, project_id: str, title: str, created_date: date | None = None
) -> Path:
    validate_project_id(project_id)
    project_dir = vault_root / "projects" / project_id
    if project_dir.exists() or project_id in load_owners(vault_root):
        raise FileExistsError(project_dir)
    template = vault_root / "system" / "templates" / "project"
    stamp = (created_date or date.today()).isoformat()
    shutil.copytree(template, project_dir)
    replacements = {
        "__PROJECT_ID__": project_id,
        "__TITLE__": title,
        "__DATE__": stamp,
        "__PROJECT_TYPE__": "software",
    }
    for path in project_dir.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".toml"}:
            text = path.read_text(encoding="utf-8")
            for source, replacement in replacements.items():
                text = text.replace(source, replacement)
            path.write_text(text, encoding="utf-8")
    register_owner(vault_root, project_id, "codex")
    return project_dir
