"""Project-first Markdown search."""

from dataclasses import dataclass
from pathlib import Path

from .metadata import iter_markdown, parse_document


@dataclass(frozen=True)
class SearchHit:
    path: Path
    title: str
    doc_type: str
    status: str
    score: int
    excerpt: str


def search_documents(vault_root: Path, project_id: str, query: str, scope: str = "project", limit: int = 5) -> list[SearchHit]:
    if scope not in {"project", "global"}:
        raise ValueError("scope must be project or global")
    project = vault_root / "projects" / project_id
    roots = [project] if scope == "project" else [project, vault_root / "wiki", vault_root / "projects"]
    seen, hits = set(), []
    query_lower = query.lower()
    for path in iter_markdown(roots):
        relative = path.relative_to(vault_root)
        if not any(part in {"ssot", "notes", "sources", "inbox", "concepts", "entities"} for part in relative.parts):
            continue
        if relative in seen:
            continue
        seen.add(relative)
        document = parse_document(path)
        haystack = f"{document.title}\n{document.body}".lower()
        if query_lower not in haystack and query_lower not in {tag.lower() for tag in document.tags}:
            continue
        score = 100 if path.is_relative_to(project) else (0 if path.is_relative_to(vault_root / "wiki") else -25)
        score += 50 if document.doc_type == "ssot" and document.status == "approved" else 0
        score += 25 if document.doc_type == "note" and document.status == "verified" else 0
        score += 20 if query_lower in document.title.lower() else 0
        score += 10 if query_lower in {tag.lower() for tag in document.tags} else 0
        score += 5 if query_lower in document.body.lower() else 0
        hits.append(SearchHit(relative, document.title, document.doc_type, document.status, score, document.body[:160]))
    return sorted(hits, key=lambda hit: (-hit.score, hit.path.as_posix()))[:limit]
