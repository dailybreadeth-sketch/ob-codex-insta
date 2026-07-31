"""Concise deterministic vault diagnostics."""
from dataclasses import dataclass
from pathlib import Path
from .config_policy import validate_project_config
from .metadata import parse_project_manifest

@dataclass(frozen=True)
class Diagnostic:
    check: str; status: str; path: str; message: str

def run_doctor(vault_root: Path, project_id: str | None = None, quick: bool = False) -> list[Diagnostic]:
    results=[]
    if not (vault_root / ".codex/config.toml").is_file(): results.append(Diagnostic("structure","fail",".codex/config.toml","missing root config"))
    if not project_id: return results
    project=vault_root/"projects"/project_id
    for name in ("AGENTS.md","PROJECT.md",".codex/config.toml","inbox","ssot","notes","sources","work","outputs","audit",".index"):
        if not (project/name).exists(): results.append(Diagnostic("structure","fail",str(project/name),"missing required path"))
    try: parse_project_manifest(project/"PROJECT.md")
    except (OSError,ValueError) as error: results.append(Diagnostic("metadata","fail",str(project/"PROJECT.md"),str(error)))
    for error in validate_project_config(vault_root,project): results.append(Diagnostic("config","fail",str(project/".codex/config.toml"),error))
    return results
