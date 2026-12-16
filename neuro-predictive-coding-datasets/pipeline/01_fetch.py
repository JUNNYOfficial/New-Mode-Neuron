"""阶段一·检索：从公开仓库检索候选数据集。

骨架：定义 provider 注册表与统一输出格式。真实抓取逻辑待实现，
仅提供 mock provider 用于打通「检索 -> 入库」流程。
"""

from __future__ import annotations

import argparse
import logging
from typing import Callable

import common

log = logging.getLogger("fetch")

Provider = Callable[[str], list[dict]]


def provider_openneuro(query: str) -> list[dict]:
    raise NotImplementedError("TODO: 通过 OpenNeuro GraphQL/API 检索，返回候选记录")


def provider_dandi(query: str) -> list[dict]:
    raise NotImplementedError("TODO: 通过 DANDI API 检索 NWB 数据集")


def provider_allen(query: str) -> list[dict]:
    raise NotImplementedError("TODO: 通过 Allen SDK / API 检索 Brain Observatory 数据")


def provider_mock(query: str) -> list[dict]:
    """演示用：返回结构一致的候选记录，便于跑通后续步骤。"""
    return [
        {
            "name": f"{query or 'example'} 示例候选 (mock)",
            "source": {"url": "https://example.org/mock", "repository": "mock"},
            "modality": "fmri",
            "license": "CC-BY-4.0",
            "access": "open",
            "notes": "mock 记录，仅用于演示 pipeline 结构",
        }
    ]


PROVIDERS: dict[str, Provider] = {
    "openneuro": provider_openneuro,
    "dandi": provider_dandi,
    "allen": provider_allen,
    "mock": provider_mock,
}


def write_inventory(records: list[dict], out_path: str) -> None:
    common.write_json({"candidates": records}, out_path)
    log.info("写入 %d 条候选到 %s", len(records), out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="检索公开数据集候选")
    parser.add_argument("--list", action="store_true", help="列出可用 provider")
    parser.add_argument("--provider", choices=sorted(PROVIDERS), help="provider 名称")
    parser.add_argument("--query", default="", help="检索关键词")
    parser.add_argument("--out", help="输出 JSON 路径（默认 inventories/raw_candidates.json）")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    common.setup_logging(args.verbose)

    if args.list:
        for name in sorted(PROVIDERS):
            print(name)
        return

    if not args.provider:
        parser.error("需要 --provider 或 --list")

    records = PROVIDERS[args.provider](args.query)
    cfg = common.load_config()
    out = args.out or str(common.resolve_path(cfg, "inventories") / "raw_candidates.json")
    write_inventory(records, out)


if __name__ == "__main__":
    main()
