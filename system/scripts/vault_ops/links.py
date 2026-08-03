"""Check local Markdown links without entering foreign-owned projects."""

from dataclasses import dataclass
import os
from pathlib import Path
import re
from typing import Sequence
from urllib.parse import unquote, urlsplit

from .ownership import load_owners


MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\n]+)\)")
MARKDOWN_SUFFIXES = {".md", ".markdown"}
EXCLUDED_DIRECTORIES = {
    ".git",
    ".index",
    ".next",
    ".superpowers",
    ".venv",
    ".worktrees",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "venv",
}


@dataclass(frozen=True, order=True)
class BrokenLink:
    source: Path
    target: str


def _without_fenced_code(text: str) -> str:
    visible: list[str] = []
    fence: str | None = None
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        marker = stripped[:3]
        if fence is None and marker in {"```", "~~~"}:
            fence = marker
            visible.append("\n")
        elif fence is not None:
            if stripped.startswith(fence):
                fence = None
            visible.append("\n")
        else:
            visible.append(line)
    return "".join(visible)


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError:
        return False
    return True


def _destination(raw: str) -> str | None:
    value = raw.strip()
    if value.startswith("<"):
        closing = value.find(">")
        if closing < 0:
            return None
        value = value[1:closing]
    else:
        value = value.split(maxsplit=1)[0]
    lowered = value.lower()
    if (
        not value
        or value.startswith(("#", "/"))
        or lowered.startswith(("http://", "https://", "mailto:", "data:"))
    ):
        return None
    parsed = urlsplit(value)
    if parsed.scheme or not parsed.path:
        return None
    return unquote(parsed.path)


def _markdown_files(
    vault_root: Path,
    roots: Sequence[Path],
    foreign_projects: tuple[Path, ...],
) -> list[Path]:
    files: set[Path] = set()
    for root in roots:
        resolved = root.resolve()
        if any(_is_within(resolved, project) for project in foreign_projects):
            continue
        if resolved.is_file():
            if resolved.suffix.lower() in MARKDOWN_SUFFIXES:
                files.add(resolved)
            continue
        if not resolved.is_dir():
            continue
        for current, directories, names in os.walk(resolved):
            current_path = Path(current)
            directories[:] = [
                name
                for name in directories
                if name not in EXCLUDED_DIRECTORIES
                and not any(
                    _is_within(current_path / name, project)
                    for project in foreign_projects
                )
            ]
            for name in names:
                path = current_path / name
                if path.suffix.lower() in MARKDOWN_SUFFIXES:
                    files.add(path)
    return sorted(files)


def check_markdown_links(
    vault_root: Path,
    roots: Sequence[Path],
) -> list[BrokenLink]:
    vault_root = vault_root.resolve()
    foreign_projects = tuple(
        (vault_root / "projects" / project_id).resolve()
        for project_id, ownership in load_owners(vault_root).items()
        if ownership.owner == "antigravity"
    )
    broken: set[BrokenLink] = set()
    for source in _markdown_files(vault_root, roots, foreign_projects):
        text = _without_fenced_code(source.read_text(encoding="utf-8"))
        for match in MARKDOWN_LINK.finditer(text):
            raw_target = match.group(1).strip()
            destination = _destination(raw_target)
            if destination is None:
                continue
            if not (source.parent / destination).resolve().exists():
                broken.add(
                    BrokenLink(source.relative_to(vault_root), raw_target)
                )
    return sorted(broken)
