"""校验 dataset manifest 是否符合 schema/dataset.schema.json。

优先使用 jsonschema（完整 Draft7 校验）；未安装时回退到最小校验
（必填字段 + 枚举值），保证零依赖也能跑通。
"""

from __future__ import annotations

import argparse
import logging

import common

log = logging.getLogger("validate")

try:
    import jsonschema  # type: ignore

    HAS_JSONSCHEMA = True
except ImportError:  # pragma: no cover - 依赖可选
    HAS_JSONSCHEMA = False


def validate_manifest(manifest: dict, schema: dict) -> list[str]:
    """返回错误列表，空列表表示通过。"""
    errors: list[str] = []

    if HAS_JSONSCHEMA:
        validator = jsonschema.Draft7Validator(schema)
        for err in sorted(validator.iter_errors(manifest), key=lambda e: list(e.path)):
            loc = "/".join(map(str, err.path)) or "/"
            errors.append(f"{loc}: {err.message}")
        return errors

    # 回退最小校验
    for field in schema.get("required", []):
        if field not in manifest:
            errors.append(f"缺少必填字段: {field}")
    for name, spec in schema.get("properties", {}).items():
        if name in manifest and "enum" in spec and manifest[name] not in spec["enum"]:
            errors.append(f"{name}: {manifest[name]!r} 不在允许值 {spec['enum']} 中")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="校验 dataset manifest")
    parser.add_argument("manifest", help="manifest.json 路径")
    parser.add_argument("--schema", help="schema 路径（默认取 config.json 中 paths.schema）")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    common.setup_logging(args.verbose)
    cfg = common.load_config()
    schema_path = args.schema or str(common.resolve_path(cfg, "schema"))

    manifest = common.load_json(args.manifest)
    schema = common.load_json(schema_path)

    errors = validate_manifest(manifest, schema)
    if errors:
        log.error("校验失败，共 %d 个问题：", len(errors))
        for e in errors:
            log.error("  - %s", e)
        raise SystemExit(1)
    log.info("校验通过: %s", args.manifest)


if __name__ == "__main__":
    main()
