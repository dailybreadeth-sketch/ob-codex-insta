"""Controlled Markdown metadata for the vault's canonical knowledge files."""

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Sequence

from .naming import ATOMIC_STATUSES, ATOMIC_TYPES
from .project import validate_project_id


@dataclass(frozen=True)
class Document:
    path: Path
    title: str
    doc_type: str
    status: str
    tags: tuple[str, ...]
    sources: tuple[str, ...]
    updated: str | None
    last_verified: str | None
    id: str | None
    scope: str | None
    related: tuple[str, ...]
    confidence: str | None
    created: str | None
    body: str


@dataclass(frozen=True)
class ProjectManifest:
    path: Path
    project_id: str
    status: str
    project_type: str
    updated: str
    default_search_scope: str
    active_skills: tuple[str, ...]
    validation: tuple[str, ...]


def _scalar(value: str) -> object:
    if value.startswith(("{", "[")) and not (value.startswith("[") and value.endswith("]")):
        raise ValueError("mappings are not supported")
    if value.startswith(("\"", "'")):
        if len(value) < 2 or value[-1] != value[0]:
            raise ValueError("unterminated quoted scalar")
        return value[1:-1]
    if value.startswith("["):
        items = value[1:-1].strip()
        return [] if not items else [_scalar(item.strip()) for item in items.split(",")]
    if value.lower() in {"true", "false", "null", "none"}:
        raise ValueError("booleans and nulls are not supported")
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    if not text.startswith("---\n"):
        raise ValueError("frontmatter must begin on line 1")
    lines = text.splitlines(keepends=True)
    end_index = next((index for index, line in enumerate(lines[1:], 1) if line == "---\n"), None)
    if end_index is None:
        raise ValueError("frontmatter closing delimiter is missing")

    data: dict[str, object] = {}
    active_list: str | None = None
    for raw in lines[1:end_index]:
        line = raw.rstrip("\n")
        if line.startswith("  - "):
            if active_list is None:
                raise ValueError("list item has no key")
            values = data[active_list]
            if not isinstance(values, list):
                raise ValueError("list item follows a scalar")
            value = _scalar(line[4:])
            if not isinstance(value, str):
                raise ValueError("nested lists are not supported")
            values.append(value)
            continue
        if line.startswith("  "):
            raise ValueError("nested mappings are not supported")
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        value = raw_value.strip()
        if not key or key in data:
            raise ValueError(f"invalid or duplicate key: {key}")
        if not value:
            data[key] = []
            active_list = key
            continue
        scalar = _scalar(value)
        if isinstance(scalar, list) and not all(isinstance(item, str) for item in scalar):
            raise ValueError("nested lists are not supported")
        data[key] = scalar
        active_list = None
    return data, "".join(lines[end_index + 1:])


def _string(data: dict[str, object], key: str, *, required: bool = True) -> str | None:
    value = data.get(key)
    if value is None:
        if required:
            raise ValueError(f"missing {key}")
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} must be a non-empty string")
    return value


def _string_tuple(data: dict[str, object], key: str) -> tuple[str, ...]:
    value = data.get(key, [])
    if isinstance(value, str):
        return (value,)
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise ValueError(f"{key} must be a string or list of strings")
    return tuple(value)


def _heading(body: str) -> str:
    for line in body.splitlines():
        if line.startswith("# ") and line[2:].strip():
            return line[2:].strip()
    raise ValueError("document must contain a first-level heading")


def _validate_atomic_scope(scope: str) -> None:
    if scope == "global":
        return
    if not scope.startswith("project:"):
        raise ValueError("scope must be global or project:<project-id>")
    try:
        validate_project_id(scope.removeprefix("project:"))
    except ValueError as error:
        raise ValueError("scope must be global or project:<project-id>") from error


def parse_document(path: Path) -> Document:
    data, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    doc_type = _string(data, "type")
    status = _string(data, "status")
    sources = _string_tuple(data, "sources")
    if doc_type == "ssot" and not sources:
        raise ValueError("ssot requires at least one source")
    is_atomic = doc_type in ATOMIC_TYPES
    document_id = _string(data, "id", required=is_atomic)
    scope = _string(data, "scope", required=is_atomic)
    confidence = _string(data, "confidence", required=is_atomic)
    created = _string(data, "created", required=is_atomic)
    related = _string_tuple(data, "related")
    if is_atomic:
        if "related" not in data:
            raise ValueError("missing related")
        _string(data, "title")
        _string(data, "updated")
        if status not in ATOMIC_STATUSES:
            raise ValueError("atomic status must be draft, verified, disputed, or archived")
        if not sources:
            raise ValueError("atomic note requires at least one source")
        _validate_atomic_scope(scope)
    return Document(
        path=path,
        title=_heading(body),
        doc_type=doc_type,
        status=status,
        tags=_string_tuple(data, "tags"),
        sources=sources,
        updated=_string(data, "updated", required=False),
        last_verified=_string(data, "last_verified", required=False),
        id=document_id,
        scope=scope,
        related=related,
        confidence=confidence,
        created=created,
        body=body,
    )


def parse_project_manifest(path: Path) -> ProjectManifest:
    data, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
    required = {
        "id",
        "status",
        "type",
        "updated",
        "default_search_scope",
        "active_skills",
        "validation",
    }
    unexpected = set(data) - required
    missing = required - set(data)
    if missing:
        raise ValueError(f"missing project metadata: {', '.join(sorted(missing))}")
    if unexpected:
        raise ValueError(f"unknown project metadata: {', '.join(sorted(unexpected))}")
    default_search_scope = _string(data, "default_search_scope")
    if default_search_scope != "project":
        raise ValueError("default_search_scope must be project")
    return ProjectManifest(
        path=path,
        project_id=_string(data, "id"),
        status=_string(data, "status"),
        project_type=_string(data, "type"),
        updated=_string(data, "updated"),
        default_search_scope=default_search_scope,
        active_skills=_string_tuple(data, "active_skills"),
        validation=_string_tuple(data, "validation"),
    )


def iter_markdown(roots: Sequence[Path]) -> Iterator[Path]:
    for root in roots:
        if not root.exists():
            continue
        yield from sorted(path for path in root.rglob("*.md") if path.is_file())
