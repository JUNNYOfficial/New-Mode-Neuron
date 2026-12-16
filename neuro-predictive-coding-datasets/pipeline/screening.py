"""筛选与评分共享逻辑：模态推断、E/P 标签推断、符合度评分、一票否决、分级。

打标采用「词边界正则 + 证据规则」，避免子串误匹配（如 meg⊂omega、mri⊂fmri、
cortex 泛化触发层级标签）。仍为启发式初筛，正式判定需人工复核或结构化元数据。
"""

from __future__ import annotations

import re
from typing import Any

# 模态 -> 正则模式（顺序即优先级，先命中先返回）
MODALITY_RULES: list[tuple[str, list[str]]] = [
    ("fmri", [r"\bfmri\b", r"\bmri\b", r"\bfunctional\s+mri\b", r"\bbold\b"]),
    ("meg", [r"\bmeg\b", r"\bmagnetoencephal\w*\b"]),
    ("eeg", [r"\beeg\b", r"\belectroencephal\w*\b"]),
    (
        "calcium_imaging",
        [r"\bcalcium\b", r"\btwo[- ]?photon\b", r"\b2[- ]?photon\b", r"\bminiscope\b", r"\bcell\s+population\s+imaging\b", r"\bca2\b"],
    ),
    (
        "connectomics",
        [
            r"\bconnectom\w*\b",
            r"\belectron\s+microscopy\b",
            r"\bdwi\b",
            r"\bdti\b",
            r"\btractograph\w*\b",
            r"\bwhite\s+matter\b",
            r"\bstructural\s+connectivity\b",
        ],
    ),
    (
        "electrophysiology",
        [
            r"\belectrophysiolog\w*\b",
            r"\bneuropixel\w*\b",
            r"\bspike\w*\b",
            r"\blfp\b",
            r"\blocal\s+field\s+potential\b",
            r"\bsingle[- ]?unit\b",
            r"\bmulti[- ]?unit\b",
            r"\bextracellular\b",
            r"\bintracellular\b",
            r"\bpatch[- ]?clamp\b",
        ],
    ),
]

# E/P 标签 -> 正则模式（命中任一即赋该标签）
TAG_RULES: list[tuple[str, list[str]]] = [
    (
        "E1",
        [r"\bnaturalistic\b", r"\bnatural\s+(?:image|images|scene|scenes|sound|sounds|speech|movie|movies|video|videos|stimul\w*)\b"],
    ),
    (
        "P1",
        [
            r"\b(?:movie|movies|film|films|video|videos|speech|music|melody|narrative|story|stories|sentence|sentences|syllable|syllables|serial)\b",
            r"\bsequence\w*\b",
            r"\btemporal\s+(?:sequence|structure|dynamic\w*|pattern)\b",
        ],
    ),
    (
        "P2",
        [
            r"\boddball\b",
            r"\bmmn\b",
            r"\bmismatch\s+negativity\b",
            r"\bomission\b",
            r"\bsurprise\b",
            r"\bdevian\w*\b",
            r"\bnovelty\b",
            r"\bprediction\s+error\b",
            r"\bunexpected\b",
            r"\bviolation\b",
        ],
    ),
    (
        "P3",
        [
            r"\bhierarch\w*\b",
            r"\bwhole[- ]?brain\b",
            r"\bmulti[- ]?region\w*\b",
            r"\bcross[- ]?region\w*\b",
            r"\bnetwork\w*\b",
            r"\bcircuit\w*\b",
            r"\bloop\w*\b",
            r"\bcortico[- ]\w+\b",
            r"\bthalamo[- ]\w+\b",
            r"\bcerebellar\b",
            r"\b(?:across|between)\s+(?:areas|regions|structures)\b",
        ],
    ),
    (
        "P4",
        [
            r"\blaminar\b",
            r"\blayers?\b",
            r"\bfeed[- ]?forward\b",
            r"\bback[- ]?ward\b",
            r"\bfeedback\b",
            r"\btop[- ]?down\b",
            r"\bbottom[- ]?up\b",
            r"\brecurrent\b",
            r"\bmicrocircuit\b",
            r"\bcanonical\s+circuit\b",
        ],
    ),
    (
        "P5",
        [
            r"\bexpectation\w*\b",
            r"\bpredictive\b",
            r"\bpredictions?\b",
            r"\bpriors?\b",
            r"\bcue\w*\b",
            r"\banticipat\w*\b",
            r"\bprobabil\w*\b",
            r"\blikelihood\b",
        ],
    ),
]

TARGET_MODALITIES = {"fmri", "eeg", "meg", "calcium_imaging", "electrophysiology", "connectomics"}

IMAGING_MODALITIES = {"fmri", "calcium_imaging"}

VISUAL_STIMULUS_PATTERNS = [
    r"\b(?:image|images|scene|scenes|visual|picture|pictures|photo|photos|movie|movies|video|videos|film|films|clip|clips|grating|gratings)\b",
]

AUDITORY_STIMULUS_PATTERNS = [
    r"\b(?:sound|sounds|speech|audio|auditory|music|melody|voice|voices|tone|tones)\b",
]


def _match_any(text: str, patterns: list[str]) -> bool:
    t = (text or "").lower()
    return any(re.search(p, t) for p in patterns)


def _is_visual_stimulus(text: str) -> bool:
    return _match_any(text, VISUAL_STIMULUS_PATTERNS)


def _is_auditory_stimulus(text: str) -> bool:
    return _match_any(text, AUDITORY_STIMULUS_PATTERNS)


def infer_modality(text: str) -> str | None:
    for modality, patterns in MODALITY_RULES:
        if _match_any(text, patterns):
            return modality
    return None


def _infer_e3(text: str, modality: str | None, eff: set[str]) -> bool:
    """基于模态的规则推理：E3（刺激统计结构可用）。

    仅在成像类模态（fMRI / 钙成像）下，且「自然刺激(E1) + 视觉或听觉刺激」成立时，
    才推出 E3；其余模态不赋 E3。
    """
    if modality not in IMAGING_MODALITIES:
        return False
    return "E1" in eff and (_is_visual_stimulus(text) or _is_auditory_stimulus(text))


def infer_pc_tags(text: str, modality: str | None = None) -> dict[str, list[str]]:
    efficient: list[str] = []
    predictive: list[str] = []
    for tag, patterns in TAG_RULES:
        if not _match_any(text, patterns):
            continue
        if tag.startswith("E"):
            efficient.append(tag)
        else:
            predictive.append(tag)

    eff = set(efficient)
    pred = set(predictive)

    # E3 不来自关键词，改由基于模态的规则推理给出。
    if _infer_e3(text, modality, eff):
        eff.add("E3")

    return {
        "efficient_coding": sorted(eff),
        "predictive_coding": sorted(pred),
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
