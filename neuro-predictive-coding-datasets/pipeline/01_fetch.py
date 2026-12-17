"""阶段一·检索：从公开仓库检索候选数据集。

已实现 OpenNeuro（GraphQL）与 DANDI（REST）真实抓取；Allen 待接 SDK。
统一输出规范化的候选记录，供 04_screen.py 做多轮筛选。
"""

from __future__ import annotations

import argparse
import json
import logging
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

import common

log = logging.getLogger("fetch")

Provider = Callable[[str, int], list[dict]]


def _http_json(url: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def _as_list(v) -> list:
    if v is None:
        return []
    if isinstance(v, str):
        return [v]
    return list(v)


def _to_text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, (list, tuple)):
        return " ".join(_to_text(x) for x in v)
    if isinstance(v, dict):
        return " ".join(_to_text(x) for x in v.values())
    return str(v)


def _extract_license(meta: dict) -> str | None:
    lic = meta.get("license")
    if not lic:
        return None
    if isinstance(lic, str):
        return lic
    if isinstance(lic, list):
        parts = []
        for item in lic:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                parts.append(item.get("name") or item.get("identifier") or "")
        return "; ".join(p for p in parts if p) or None
    return None


def provider_openneuro(query: str, limit: int = 40) -> list[dict]:
    gql = {
        "query": (
            "query($first: Int) { datasets(first: $first) "
            "{ edges { node { id name public metadata { modalities species studyDesign studyDomain tasksCompleted } "
            "latestSnapshot { description { Name } readme } } } } }"
        ),
        "variables": {"first": limit},
    }
    data = _http_json("https://openneuro.org/crn/graphql", payload=gql)
    if "errors" in data:
        log.warning("OpenNeuro 返回错误: %s", data["errors"])
        return []

    records = []
    for edge in data.get("data", {}).get("datasets", {}).get("edges", []):
        node = edge.get("node", {})
        did = node.get("id")
        name = node.get("name", "")
        meta = node.get("metadata", {}) or {}
        modalities = _as_list(meta.get("modalities"))
        species = _as_list(meta.get("species"))
        snap = node.get("latestSnapshot") or {}
        desc_name = (snap.get("description") or {}).get("Name") or ""
        readme = (snap.get("readme") or "")[:2500]
        study_design = _to_text(meta.get("studyDesign"))
        study_domain = _to_text(meta.get("studyDomain"))
        tasks = _to_text(meta.get("tasksCompleted"))
        records.append(
            {
                "id": f"openneuro:{did}",
                "name": name,
                "source": {"url": f"https://openneuro.org/datasets/{did}", "repository": "OpenNeuro"},
                "access": "open" if node.get("public") else "registered",
                "license": None,
                "size_gb": None,
                "n_subjects": None,
                "species": species,
                "source_modalities": modalities,
                "raw_keywords": " ".join(
                    [name, desc_name, readme, study_design, study_domain, tasks] + modalities + species
                ),
            }
        )
    return records


def provider_dandi(query: str, limit: int = 40) -> list[dict]:
    list_url = f"https://api.dandiarchive.org/api/dandisets/?page=1&page_size={limit}"
    data = _http_json(list_url)
    results = data.get("results", [])

    def fetch_one(item: dict) -> dict:
        ident = item.get("identifier")
        pub = item.get("most_recent_published_version") or {}
        draft = item.get("draft_version") or {}
        version = pub.get("version") or draft.get("version")
        size = pub.get("size") or draft.get("size")
        name = pub.get("name") or draft.get("name") or ""

        record = {
            "id": f"dandi:{ident}",
            "name": name,
            "source": {"url": f"https://dandiarchive.org/dandiset/{ident}", "repository": "DANDI"},
            "access": "open" if item.get("embargo_status") == "OPEN" else "restricted",
            "license": None,
            "size_gb": round(size / 1e9, 2) if size else None,
            "n_subjects": None,
            "species": [],
            "source_modalities": [],
            "raw_keywords": name,
        }
        if not version:
            return record

        try:
            info = _http_json(f"https://api.dandiarchive.org/api/dandisets/{ident}/versions/{version}/info/")
            meta = info.get("metadata", {}) or {}
            summary = meta.get("assetsSummary", {}) or {}
            record["license"] = _extract_license(meta)
            record["n_subjects"] = summary.get("numberOfSubjects")
            record["species"] = [s.get("name", "") for s in _as_list(summary.get("species")) if isinstance(s, dict)]
            approaches = [a.get("name", "") for a in _as_list(summary.get("approach")) if isinstance(a, dict)]
            techniques = [t.get("name", "") for t in _as_list(summary.get("measurementTechnique")) if isinstance(t, dict)]
            measured = _as_list(summary.get("variableMeasured"))
            description = meta.get("description") or ""
            keywords = [str(k) for k in _as_list(meta.get("keywords"))]
            study_target = _to_text(meta.get("studyTarget"))
            protocol = _to_text(meta.get("protocol"))
            record["source_modalities"] = approaches
            record["raw_keywords"] = " ".join(
                [name, description, study_target, protocol] + keywords + approaches + techniques + [str(m) for m in measured]
            )
        except Exception as e:  # 单个 dandiset 失败不阻断整体
            log.warning("跳过 %s: %s", ident, e)
        return record

    with ThreadPoolExecutor(max_workers=8) as ex:
        return list(ex.map(fetch_one, results))


def provider_allen(query: str, limit: int = 40) -> list[dict]:
    raise NotImplementedError("TODO: 通过 Allen SDK / API 检索 Brain Observatory 数据")


def provider_mock(query: str, limit: int = 40) -> list[dict]:
    """演示用：返回结构一致的候选记录，便于跑通后续步骤。"""
    return [
        {
            "id": "mock:001",
            "name": f"{query or 'example'} 示例候选 (mock)",
            "source": {"url": "https://example.org/mock", "repository": "mock"},
            "access": "open",
            "license": "CC-BY-4.0",
            "size_gb": None,
            "n_subjects": None,
            "species": [],
            "source_modalities": ["fMRI"],
            "raw_keywords": f"{query} natural image fmri",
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
    parser.add_argument("--query", default="", help="检索关键词（部分 provider 忽略）")
    parser.add_argument("--limit", type=int, default=40, help="每个 provider 拉取的最大条数")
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

    records = PROVIDERS[args.provider](args.query, args.limit)
    cfg = common.load_config()
    out = args.out or str(common.resolve_path(cfg, "inventories") / "raw_candidates.json")
    write_inventory(records, out)


if __name__ == "__main__":
    main()
