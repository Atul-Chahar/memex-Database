"""Config loader for Memex MCP server.

Loads config.yaml relative to the package root and resolves env:VAR references
to environment variables.
"""

import os
from pathlib import Path

import yaml


def _find_config() -> Path:
    """Locate config.yaml relative to this file (src/config.py -> ../config.yaml)."""
    here = Path(__file__).resolve().parent
    candidates = [
        here.parent / "config.yaml",
        here.parent.parent / "config.yaml",
        Path.cwd() / "config.yaml",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(
        f"config.yaml not found. Looked in: {[str(c) for c in candidates]}"
    )


def _resolve_env(value):
    """Resolve 'env:VAR_NAME' references in config values."""
    if isinstance(value, str) and value.startswith("env:"):
        var_name = value[4:]
        resolved = os.environ.get(var_name, "")
        if not resolved:
            print(f"[WARN] Environment variable {var_name} not set", flush=True)
        return resolved
    if isinstance(value, dict):
        return {k: _resolve_env(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env(v) for v in value]
    return value


def load_config() -> dict:
    """Load config.yaml and resolve environment variable references.

    Returns:
        dict with all config values resolved (env:VAR -> actual value)
    """
    path = _find_config()
    with open(path, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    config = _resolve_env(config)

    wiki_path = config.get("wiki_path", "../wiki")
    if not os.path.isabs(wiki_path):
        wiki_path = str((path.parent / wiki_path).resolve())
    config["wiki_path"] = wiki_path

    return config
