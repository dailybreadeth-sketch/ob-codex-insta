"""Command-line dispatch for deterministic vault operations."""

import argparse
from datetime import datetime
import json
from pathlib import Path
from pathlib import PurePosixPath

from .config_policy import validate_project_config
from .doctor import run_doctor
from .metadata import parse_document, parse_project_manifest
from .project import create_project, validate_project_id
from .search import search_documents
from .audit import AuditEvent, append_event


def dispatch(vault_root: Path, arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="vault.py")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new")
    new.add_argument("project_id")
    new.add_argument("--title", required=True)
    check = commands.add_parser("project-check")
    check.add_argument("project_id")
    doctor = commands.add_parser("doctor")
    doctor.add_argument("--project")
    doctor.add_argument("--quick", action="store_true")
    search = commands.add_parser("search")
    search.add_argument("--project", required=True); search.add_argument("--scope", default="project"); search.add_argument("--query", required=True)
    promote = commands.add_parser("promote")
    promote.add_argument("--project", required=True); promote.add_argument("--source", required=True); promote.add_argument("--target", required=True); promote.add_argument("--approval")
    args = parser.parse_args(arguments)
    if args.command == "new":
        project = create_project(vault_root, args.project_id, args.title)
        print(project.relative_to(vault_root).as_posix())
        return 0
    if args.command == "project-check":
        validate_project_id(args.project_id)
        project = vault_root / "projects" / args.project_id
        for name in ("PROJECT.md", "AGENTS.md", ".codex/config.toml"):
            if not (project / name).exists():
                raise ValueError(f"missing project file: {project / name}")
        parse_project_manifest(project / "PROJECT.md")
        errors = validate_project_config(vault_root, project)
        if errors:
            raise ValueError("; ".join(errors))
        return 0
    if args.command == "doctor":
        results = run_doctor(vault_root, args.project, args.quick)
        for item in results: print(f"{item.status.upper()}\t{item.check}\t{item.path}\t{item.message}")
        return 1 if any(item.status == "fail" for item in results) else 0
    if args.command == "search":
        for hit in search_documents(vault_root, args.project, args.query, args.scope): print(hit.path.as_posix())
        return 0
    if args.command == "promote":
        if args.approval != "user": raise ValueError("promotion requires --approval user")
        project = vault_root / "projects" / args.project
        source_relative = PurePosixPath(args.source)
        target_relative = PurePosixPath(args.target)
        if source_relative.is_absolute() or ".." in source_relative.parts:
            raise ValueError("source must stay inside the project")
        if (
            target_relative.is_absolute()
            or ".." in target_relative.parts
            or not target_relative.parts
            or target_relative.parts[0] != "ssot"
        ):
            raise ValueError("target must stay inside the project ssot directory")
        source = project / source_relative
        target = project / target_relative
        if not source.is_file(): raise ValueError(f"missing source: {args.source}")
        document = parse_document(source)
        if (
            document.doc_type != "note"
            or document.status != "draft"
            or not document.sources
        ):
            raise ValueError("promotion requires a draft note with at least one source")
        source_lines = "\n".join(
            f"  - {json.dumps(item, ensure_ascii=False)}"
            for item in document.sources
        )
        text = (
            "---\n"
            "type: ssot\n"
            "status: approved\n"
            f"last_verified: {datetime.now().astimezone().date().isoformat()}\n"
            "sources:\n"
            f"{source_lines}\n"
            "---\n"
            f"{document.body}"
        )
        target.parent.mkdir(parents=True, exist_ok=True); target.write_text(text, encoding="utf-8")
        append_event(vault_root, project, AuditEvent(datetime.now().astimezone().isoformat(), args.project, "ssot.update", "approved note promotion", "success", target=args.target, sources=(args.source,), approval="user"))
        print(target.relative_to(vault_root).as_posix()); return 0
    return 2
