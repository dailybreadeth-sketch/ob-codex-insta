"""Keep project Codex configuration within root safety boundaries."""

from pathlib import Path
import tomllib

ALLOWED_SCALARS = {"model", "model_reasoning_effort"}
ALLOWED_TABLES = {"tools", "skills", "mcp_servers"}
FORBIDDEN_PREFIXES = {"approval_policy", "sandbox_mode", "sandbox_workspace_write", "hooks", "model_provider", "model_providers", "openai_base_url", "chatgpt_base_url", "notify", "otel", "profile", "profiles"}


def validate_project_config(vault_root: Path, project_dir: Path) -> list[str]:
    path = project_dir / ".codex" / "config.toml"
    if not path.exists():
        return [f"missing project config: {path.relative_to(vault_root)}"]
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        root = tomllib.loads((vault_root / ".codex" / "config.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        return [f"invalid config: {error}"]
    errors = []
    for key in data:
        if key in FORBIDDEN_PREFIXES:
            errors.append(f"project config may not set {key}")
        elif key not in ALLOWED_SCALARS | ALLOWED_TABLES:
            errors.append(f"project config key is not allowed: {key}")
    tools = data.get("tools", {})
    if not isinstance(tools, dict) or set(tools) - {"web_search"}:
        errors.append("project tools may only set tools.web_search")
    skills = data.get("skills", {})
    if skills and (not isinstance(skills, dict) or set(skills) - {"config"}):
        errors.append("project skills may only set skills.config")
    mcps = data.get("mcp_servers", {})
    root_mcps = root.get("mcp_servers", {})
    if not isinstance(mcps, dict):
        errors.append("project mcp_servers must be a table")
    else:
        for name, values in mcps.items():
            if name not in root_mcps:
                errors.append(f"project config may not define mcp_servers.{name}")
            elif not isinstance(values, dict) or set(values) - {"enabled", "enabled_tools", "disabled_tools", "default_tools_approval_mode", "tools"}:
                errors.append(f"project mcp settings are not allowed: {name}")
    return errors
