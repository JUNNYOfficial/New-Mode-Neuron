"""pipeline 公共工具：配置加载、路径解析、日志、JSON 读写。"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

PIPELINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PIPELINE_DIR.parent


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def load_config() -> dict[str, Any]:
    with open(PIPELINE_DIR / "config.json", "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_path(cfg: dict[str, Any], key: str) -> Path:
    """把 config.json 中 paths.<key> 解析为绝对路径（相对路径以 pipeline/ 为基准）。"""
    raw = Path(cfg["paths"][key])
    if not raw.is_absolute():
        raw = (PIPELINE_DIR / raw).resolve()
    return raw


def load_json(path: str | Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(data: dict[str, Any], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
