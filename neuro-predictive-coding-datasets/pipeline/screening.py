"""筛选与评分共享逻辑：模态推断、E/P 标签推断、符合度评分、一票否决、分级。

供 03_clean.py（单数据集二次清洗）与 04_screen.py（批量多轮筛选）复用。
关键词映射为启发式初筛，正式判定需人工复核或读取结构化元数据。
"""

from __future__ import annotations

from typing import Any

# 关键词 -> 目标模态（顺序即优先级，先命中先返回）
MODALITY_KEYWORDS: list[tuple[str, list[str]]] = [
    ("fmri", ["fmri", "functional mri", "functional magnetic", "bold", "mri"]),
    ("meg", ["magnetoencephalog", " meg", "meg "]),
    ("eeg", ["electroencephalog", " eeg", "eeg "]),
    (
        "calcium_imaging",
        [
            "calcium imaging",
            "two-photon",
            "two photon",
            "2-photon",
            "cell population imaging",
            "miniscope",
            "ca2+ imaging",
        ],
    ),
    (
        "connectomics",
        [
            "connectom",
            "electron microscopy",
            "em volume",
            "dwi",
            "dti",
            "tractograph",
            "white matter",
            "structural connectivity",
        ],
    ),
    (
        "electrophysiology",
        [
            "electrophysiolog",
            "neuropixel",
            "spike",
            "local field potential",
            "lfp",
            "single-unit",
            "single unit",
            "multi-unit",
            "extracellular",
            "intracellular",
            "patch clamp",
        ],
    ),
]

# 关键词 -> E/P 标签（启发式，同一关键词可命中多个标签）
TAG_KEYWORDS: list[tuple[str, list[str]]] = [
    ("E1", ["natural scene", "natural image", "naturalistic", "natural movie", "natural sound", "natural speech", "natural stimuli", "natural video"]),
    ("E3", ["natural scene", "natural image", "natural sound", "natural speech", "naturalistic"]),
    ("P1", ["movie", "speech", "video", "sequence", "time series", "music", "story", "narrative", "dynamic"]),
    ("P2", ["oddball", "mmn", "mismatch negativity", "omission", "surprise", "deviance", "novelty"]),
    ("P3", ["cortex", "cortical", "hierarch", "multi-region", "multi region", "cross-region", "whole brain", "whole-brain"]),
    ("P4", ["laminar", "layer", "feedforward", "feedback", "top-down", "bottom-up"]),
    ("P5", ["expectation", "predictive", "prediction", "prior", "cue", "anticipat", "probabilistic"]),
]

TARGET_MODALITIES = {"fmri", "eeg", "meg", "calcium_imaging", "electrophysiology", "connectomics"}


def infer_modality(text: str) -> str | None:
    t = (text or "").lower()
    for modality, kws in MODALITY_KEYWORDS:
        if any(k in t for k in kws):
            return modality
    return None


def infer_pc_tags(text: str) -> dict[str, list[str]]:
    t = (text or "").lower()
    efficient: list[str] = []
    predictive: list[str] = []
    for tag, kws in TAG_KEYWORDS:
        if not any(k in t for k in kws):
            continue
        if tag.startswith("E"):
            efficient.append(tag)
        else:
            predictive.append(tag)
    return {
        "efficient_coding": sorted(set(efficient)),
        "predictive_coding": sorted(set(predictive)),
    }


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
