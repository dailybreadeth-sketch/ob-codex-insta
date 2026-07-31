"""Command-line dispatch for deterministic vault operations."""

import argparse
from pathlib import Path

from .config_policy import validate_project_config
from .metadata import parse_project_manifest
from .project import create_project, validate_project_id


def dispatch(vault_root: Path, arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="vault.py")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new")
    new.add_argument("project_id")
    new.add_argument("--title", required=True)
    check = commands.add_parser("project-check")
    check.add_argument("project_id")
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
    return 2
