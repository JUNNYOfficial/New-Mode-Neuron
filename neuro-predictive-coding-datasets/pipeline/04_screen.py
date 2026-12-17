"""多轮筛选：模态过滤 -> 访问/许可 -> E/P 打标 -> 评分分级。

输入为 01_fetch.py 产出的候选 JSON（可多个，自动合并）。

用法：
  python pipeline/04_screen.py \
      --input inventories/raw_openneuro.json inventories/raw_dandi.json
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import common
import screening

log = logging.getLogger("screen")


def load_candidates(paths: list[str]) -> list[dict]:
    candidates: list[dict] = []
    for p in paths:
        data = common.load_json(p)
        items = data.get("candidates", data if isinstance(data, list) else [])
        candidates.extend(items)
    return candidates


def round1_modality(candidates: list[dict]) -> tuple[list[dict], list[dict]]:
    kept, dropped = [], []
    for c in candidates:
        text = c.get("raw_keywords", "") or c.get("name", "")
        modality = screening.infer_modality(text)
        c["modality"] = modality
        (kept if modality in screening.TARGET_MODALITIES else dropped).append(c)
    return kept, dropped


def round2_access(candidates: list[dict]) -> tuple[list[dict], list[dict]]:
    kept, dropped = [], []
    for c in candidates:
        if c.get("access") == "restricted":
            dropped.append(c)
            continue
        c["license_pending"] = not c.get("license")
        kept.append(c)
    return kept, dropped


def round3_tagging(candidates: list[dict]) -> list[dict]:
    for c in candidates:
        text = c.get("raw_keywords", "") or c.get("name", "")
        c["pc_criteria"] = screening.infer_pc_tags(text, c.get("modality"))
    return candidates


def round4_score(candidates: list[dict], cfg: dict) -> list[dict]:
    for c in candidates:
        manifest = {"modality": c.get("modality"), "pc_criteria": c.get("pc_criteria", {})}
        tags, score = screening.score_conformance(cfg, manifest)
        c["conformance_score"] = score
        c["tags"] = sorted(tags)
        veto = []
        if c.get("access") == "restricted":
            veto.append("受限数据")
        if not c.get("modality"):
            veto.append("模态缺失")
        c["grade"] = screening.grade(cfg, score, veto)
    candidates.sort(key=lambda c: c["conformance_score"], reverse=True)
    return candidates


def write_round(candidates: list[dict], out_dir: Path, name: str) -> Path:
    out = out_dir / name
    common.write_json({"candidates": candidates}, out)
    log.info("[%s] 保留 %d 条 -> %s", name, len(candidates), out)
    return out


def write_summary(candidates: list[dict], out_dir: Path) -> Path:
    lines = [
        "# 筛选结果汇总",
        "",
        "| 评分 | 等级 | ID | 名称 | 模态 | 标签 | 许可 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in candidates:
        lic = c.get("license") or ("待核实" if c.get("license_pending") else "-")
        lines.append(
            f"| {c['conformance_score']} | {c['grade']} | {c['id']} | {c['name'][:40]} | "
            f"{c['modality']} | {','.join(c['tags']) or '-'} | {lic} |"
        )
    out = out_dir / "screening_summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("汇总已写入 %s", out)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="多轮筛选候选数据集")
    parser.add_argument("--input", nargs="+", required=True, help="候选 JSON 文件（可多个）")
    parser.add_argument("--out-dir", help="输出目录（默认 inventories/）")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    common.setup_logging(args.verbose)
    cfg = common.load_config()
    out_dir = Path(args.out_dir) if args.out_dir else common.resolve_path(cfg, "inventories")
    out_dir.mkdir(parents=True, exist_ok=True)

    candidates = load_candidates(args.input)
    log.info("输入候选 %d 条", len(candidates))

    r1, dropped_modality = round1_modality(candidates)
    write_round(r1, out_dir, "screen_round1_modality.json")

    r2, dropped_access = round2_access(r1)
    write_round(r2, out_dir, "screen_round2_access.json")

    r3 = round3_tagging(r2)
    write_round(r3, out_dir, "screen_round3_tagged.json")

    r4 = round4_score(r3, cfg)
    write_round(r4, out_dir, "screen_round4_ranked.json")
    write_summary(r4, out_dir)

    print(
        f"\n轮次统计: 输入={len(candidates)} -> 模态={len(r1)} -> 访问/许可={len(r2)} -> 打分={len(r4)}"
    )
    print(f"丢弃: 模态不符={len(dropped_modality)}, 受限={len(dropped_access)}")


if __name__ == "__main__":
    main()
