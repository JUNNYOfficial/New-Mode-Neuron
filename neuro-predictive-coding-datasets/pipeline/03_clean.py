"""阶段二·二次清洗：科学筛选打分 -> 分模态数据清洗 -> 质量报告。

科学筛选（符合度评分 + 一票否决）与质量报告可直接运行；
分模态数据清洗为 TODO 桩，待接入具体实现。
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Any

import common

log = logging.getLogger("clean")


def applicable_tags(cfg: dict, modality: str) -> list[str]:
    return list(cfg["criteria"]["modality_applicability"].get(modality, []))


def collect_tags(manifest: dict) -> set[str]:
    pc = manifest.get("pc_criteria", {}) or {}
    tags: set[str] = set()
    for key in ("efficient_coding", "predictive_coding"):
        for t in pc.get(key, []) or []:
            tags.add(t)
    return tags


def score_conformance(cfg: dict, manifest: dict) -> tuple[set[str], float]:
    """按模态适用标准计算加权覆盖率，返回 (命中标签集, 评分)。"""
    modality = manifest.get("modality", "")
    applicable = applicable_tags(cfg, modality)
    tags = collect_tags(manifest)
    weights = cfg["criteria"]["conformance"].get("weights", {})
    if not applicable:
        return tags, 0.0
    total = sum(float(weights.get(t, 1.0)) for t in applicable)
    hit = sum(float(weights.get(t, 1.0)) for t in applicable if t in tags)
    return tags, round(hit / total, 3)


def check_veto(manifest: dict) -> list[str]:
    """一票否决项（骨架级启发式，正式判定仍需人工复核）。"""
    reasons: list[str] = []
    license_ = (manifest.get("license") or "").strip().lower()
    if not license_ or license_ in {"unknown", "na", "n/a", "unspecified"}:
        reasons.append("许可不明确")
    if manifest.get("access") == "restricted":
        reasons.append("受限数据，需确认可获取方式")
    if not manifest.get("modality"):
        reasons.append("关键元数据缺失(模态)")
    return reasons


def clean_by_modality(manifest: dict) -> None:
    """分模态数据清洗入口。真实清洗待实现，当前仅记录调用。"""
    modality = manifest.get("modality")
    log.info("数据清洗(骨架): modality=%s", modality)
    handlers = {
        "fmri": _clean_fmri,
        "eeg": _clean_eeg,
        "meg": _clean_meg,
        "calcium_imaging": _clean_calcium,
        "electrophysiology": _clean_ephys,
        "connectomics": _clean_connectome,
    }
    handler = handlers.get(modality)
    if handler is None:
        log.warning("未注册该模态的清洗实现: %s", modality)
        return
    handler()


def _clean_fmri() -> None:
    log.warning("TODO: 头动校正 / slice-timing / ICA-AROMA / 标准空间配准")


def _clean_eeg() -> None:
    log.warning("TODO: ICA 去伪迹 / 坏通道坏段剔除 / 重参考")


def _clean_meg() -> None:
    log.warning("TODO: SSP/ICA 去伪迹 / 源重构(可选)")


def _clean_calcium() -> None:
    log.warning("TODO: 运动校正 / ROI 提取 QC / ΔF/F / 去卷积")


def _clean_ephys() -> None:
    log.warning("TODO: spike sorting QC / 坏通道剔除 / LFP 滤波")


def _clean_connectome() -> None:
    log.warning("TODO: 连接矩阵归一化 / 层级方向标注")


def grade(cfg: dict, score: float, veto: list[str]) -> str:
    if veto:
        return "C (需人工复核)"
    high = cfg["criteria"]["conformance"]["high_threshold"]
    mid = cfg["criteria"]["conformance"]["mid_threshold"]
    if score >= high:
        return "A"
    if score >= mid:
        return "B"
    return "C"


def write_quality_report(
    cfg: dict,
    manifest: dict,
    tags: set[str],
    score: float,
    veto: list[str],
    out_dir: Path,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    did = manifest.get("dataset_id", "unknown")
    path = out_dir / f"{did}.md"
    lines = [
        f"# 质量报告：{did}",
        "",
        f"- 符合度评分：{score}",
        f"- 命中标签：{', '.join(sorted(tags)) or '无'}",
        f"- 质量分级：{grade(cfg, score, veto)}",
        f"- 一票否决：{', '.join(veto) if veto else '无'}",
        f"- 模态：{manifest.get('modality', '未知')}",
        f"- 清洗状态：{manifest.get('cleaning_status', 'raw')}",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run(manifest_path: str) -> None:
    cfg = common.load_config()
    manifest = common.load_json(manifest_path)

    tags, score = score_conformance(cfg, manifest)
    veto = check_veto(manifest)

    log.info("科学筛选: 命中标签=%s 评分=%s 否决=%s", sorted(tags), score, veto)
    clean_by_modality(manifest)

    out_dir = common.resolve_path(cfg, "quality")
    report = write_quality_report(cfg, manifest, tags, score, veto, out_dir)
    log.info("质量报告已生成: %s", report)

    manifest["cleaning_status"] = "cleaned" if not veto else "ingested"
    common.write_json(manifest, manifest_path)
    log.info("状态已更新: %s -> %s", manifest_path, manifest["cleaning_status"])


def main() -> None:
    parser = argparse.ArgumentParser(description="二次清洗：打分 + 分模态清洗 + 质量报告")
    parser.add_argument("manifest", help="manifest.json 路径")
    parser.add_argument("--score-only", action="store_true", help="仅计算符合度评分，不执行清洗")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    common.setup_logging(args.verbose)

    if args.score_only:
        cfg = common.load_config()
        manifest = common.load_json(args.manifest)
        tags, score = score_conformance(cfg, manifest)
        print(f"tags={sorted(tags)} score={score} veto={check_veto(manifest)}")
        return

    run(args.manifest)


if __name__ == "__main__":
    main()
