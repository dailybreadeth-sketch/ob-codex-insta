"""Command-line dispatch for deterministic vault operations."""

import argparse
from pathlib import Path

from .project import create_project


def dispatch(vault_root: Path, arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="vault.py")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new")
    new.add_argument("project_id")
    new.add_argument("--title", required=True)
    args = parser.parse_args(arguments)
    if args.command == "new":
        project = create_project(vault_root, args.project_id, args.title)
        print(project.relative_to(vault_root).as_posix())
        return 0
    return 2
