"""Stable entry point for vault commands."""

from pathlib import Path
import sys

from vault_ops.cli import dispatch


def main(arguments: list[str]) -> int:
    vault_root = Path(__file__).resolve().parents[2]
    try:
        return dispatch(vault_root, arguments)
    except (FileExistsError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
