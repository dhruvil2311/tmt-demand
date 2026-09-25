from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(os.getenv("ML_PROJECT_ROOT", Path(__file__).resolve().parents[3]))
CONFIG_PATH = ROOT / "configs" / "config.yaml"
PARAMS_PATH = ROOT / "params.yaml"


def _expand(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _expand(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_expand(v) for v in value]
    if isinstance(value, str):
        pattern = re.compile(r"\$\{([^}:]+)(?::-[^}]*)?\}")

        def repl(match: re.Match[str]) -> str:
            token = match.group(1)
            fallback_match = re.search(r":-([^}]*)", match.group(0))
            fallback = fallback_match.group(1) if fallback_match else ""
            return os.getenv(token, fallback)

        return pattern.sub(repl, value)
    return value


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return _expand(yaml.safe_load(f) or {})


def load_config() -> dict[str, Any]:
    return load_yaml(CONFIG_PATH)


def load_params() -> dict[str, Any]:
    return load_yaml(PARAMS_PATH)


def root_path(relative: str | Path) -> Path:
    return ROOT / relative
