"""Config loader for Memex API server.

Loads config.yaml relative to the parent mcp-server directory.
"""

import os
from pathlib import Path

import yaml


def _find_config() -> Path:
    here = Path(__file__).resolve().parent
    cwd = Path.cwd()
    candidates = [
        here.parent.parent / "mcp-server" / "config.yaml",
        here.parent / "config.yaml",
        cwd / "mcp-server" / "config.yaml",
        cwd / "config.yaml",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(f"config.yaml not found. Looked in: {[str(c) for c in candidates]}")


def _resolve_env(value):
    if isinstance(value, str) and value.startswith("env:"):
        var_name = value[4:]
        return os.environ.get(var_name, "")
    if isinstance(value, dict):
        return {k: _resolve_env(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env(v) for v in value]
    return value


def load_config() -> dict:
    path = _find_config()
    with open(path, encoding="utf-8") as f:
        config = yaml.safe_load(f)
    config = _resolve_env(config)
    wiki_path = config.get("wiki_path", "../wiki")
    if not os.path.isabs(wiki_path):
        wiki_path = str((path.parent / wiki_path).resolve())
    config["wiki_path"] = wiki_path
    return config