"""Command-line dispatch for deterministic vault operations."""

import argparse
from pathlib import Path

from .config_policy import validate_project_config
from .checkpoint_scope import read_staged_changes, stage_checkpoint, validate_checkpoint_changes
from .doctor import run_doctor
from .links import check_markdown_links
from .metadata import parse_project_manifest
from .ownership import register_owner
from .project import create_project, validate_project_id
from .search import search_documents


def dispatch(vault_root: Path, arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="vault.py")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new")
    new.add_argument("project_id")
    new.add_argument("--title", required=True)
    register = commands.add_parser("register")
    register.add_argument("project_id")
    register.add_argument("--owner", choices=("codex", "antigravity"), required=True)
    check = commands.add_parser("project-check")
    check.add_argument("project_id")
    doctor = commands.add_parser("doctor")
    doctor.add_argument("--project")
    doctor.add_argument("--quick", action="store_true")
    search = commands.add_parser("search")
    search.add_argument("--project", required=True); search.add_argument("--scope", default="project"); search.add_argument("--query", required=True)
    commands.add_parser("links")
    checkpoint_stage = commands.add_parser("checkpoint-stage")
    checkpoint_stage.add_argument("--runtime", choices=("codex", "antigravity"), required=True)
    checkpoint_stage.add_argument("--project")
    checkpoint_check = commands.add_parser("checkpoint-check")
    checkpoint_check.add_argument("--runtime", choices=("codex", "antigravity"), required=True)
    args = parser.parse_args(arguments)
    if args.command == "new":
        project = create_project(vault_root, args.project_id, args.title)
        print(project.relative_to(vault_root).as_posix())
        return 0
    if args.command == "register":
        path = register_owner(vault_root, args.project_id, args.owner)
        print(path.relative_to(vault_root).as_posix())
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
    if args.command == "links":
        broken = check_markdown_links(vault_root, [vault_root])
        for item in broken:
            print(f"{item.source.as_posix()} -> {item.target}")
        return 1 if broken else 0
    if args.command == "checkpoint-stage":
        changes = stage_checkpoint(vault_root, args.runtime, args.project)
        print(f"staged\t{len(changes)}")
        return 0
    if args.command == "checkpoint-check":
        changes = read_staged_changes(vault_root)
        errors = validate_checkpoint_changes(vault_root, args.runtime, changes)
        if errors:
            raise ValueError("; ".join(errors))
        print(f"checked\t{len(changes)}")
        return 0
    return 2
