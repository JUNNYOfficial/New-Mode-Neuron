# 二次清洗流程设计

清洗分两个阶段：**一次清洗（初筛）** 与 **二次清洗（深度清洗）**。状态推进为 `raw → ingested → cleaned → verified`。

```mermaid
flowchart TD
  A[检索公开数据集] --> B[一次清洗·初筛]
  B --> B1[去重 / 合并记录]
  B1 --> B2[许可与伦理合规过滤]
  B2 --> B3[格式与元数据规范化]
  B3 --> C[raw 记录入库 inventories]
  C --> D[二次清洗·深度清洗]
  D --> D1[科学筛选：按 E/P 标准打标打分]
  D1 --> D2[数据清洗：伪迹 / 坏段 / 去标识 / 标准化]
  D2 --> D3[质量分级与报告]
  D3 --> E[verified 冻结发布]
```

## 阶段一：一次清洗（初筛）

目标：从海量检索结果中筛出“可入库”的候选，产出规范 `manifest.json`（`ingested`）。

| 步骤 | 动作 | 产出 |
| --- | --- | --- |
| 1.1 检索 | 从 OpenNeuro / DANDI / Allen / CRCNS / HCP / Zenodo / Figshare / OSF 等检索候选 | `inventories/candidate_sources.md` |
| 1.2 去重 | 按 `alias` / DOI / URL 归一化去重 | 去重后的候选清单 |
| 1.3 合规 | 过滤许可不明确、伦理不合规、受限且不可获取的数据 | 合规候选 |
| 1.4 规范化 | 统一字段取值（受控词表见 schema），补全 metadata | 规范记录 |
| 1.5 校验 | 用 `schema/dataset.schema.json` 校验 manifest，文件完整性校验 | 通过校验的 manifest |

## 阶段二：二次清洗（深度清洗）

目标：确保数据集“确实符合高效 / 预测编码”且数据质量可用。

| 步骤 | 动作 | 产出 |
| --- | --- | --- |
| 2.1 科学筛选 | 按 `criteria/selection_criteria.md` 打 E/P 标签、计算 `conformance_score`、执行一票否决 | `pc_criteria` 字段 |
| 2.2 数据清洗 | 按模态执行：EEG/MEG 伪迹去除（ICA/SSP）、fMRI 运动校正与去噪、电生理 spike sorting QC / 坏通道剔除、钙成像去基线 / 去卷积（可选） | 清洗后数据 / 索引 |
| 2.3 去标识 | 人类数据去标识、剔除敏感字段 | 合规数据 |
| 2.4 标准化 | 统一采样率 / 坐标 / 命名，生成派生索引与哈希清单 | 标准化数据 + checksum |
| 2.5 质量分级 | 生成质量报告：完整性、信噪比、符合度、清洗前后对比 | `quality/<dataset_id>.md` |
| 2.6 冻结发布 | 版本冻结，状态置 `verified`，登记到索引 | 可引用版本 |

## 分模态清洗要点

- **fMRI**：头动校正、slice-timing、去噪（aCompCor / ICA-AROMA）、标准空间配准。
- **EEG / MEG**：去伪迹（ICA）、坏通道 / 坏段剔除、重参考（EEG）、源重构（MEG，可选）、事件对齐校验。
- **钙成像**：运动校正、ROI/单元提取 QC、去基线 / ΔF/F、必要时去卷积。
- **电生理**：spike sorting QC（单位质量指标）、坏通道剔除、LFP 滤波、刺激对齐。
- **连接组 / 结构**：连接矩阵对称化 / 归一化、层级方向标注、与功能数据对齐（若有）。

## 质量分级建议

| 级别 | 定义 |
| --- | --- |
| A | 高符合（score ≥ 0.7）、数据完整、清洗可复现、许可明确 |
| B | 中符合（0.4–0.7）或存在可接受的局限 |
| C | 仅作对照 / 元数据不全但可追溯 |

## 可复现性要求

- 每步清洗保留脚本、参数与版本（后续落在 `pipeline/` 代码中）。
- 关键派生数据记录来源命令与哈希，保证 `raw → cleaned` 可追溯。

## 代码骨架

| 脚本 | 对应阶段 | 说明 |
| --- | --- | --- |
| `config.json` | 全局 | 路径、E/P 标签、模态适用标准、阈值与权重 |
| `common.py` | 全局 | 配置加载、路径解析、日志、JSON 读写 |
| `01_fetch.py` | 阶段一 1.1 | 检索候选（OpenNeuro/DANDI 已实现，Allen/mock 占位） |
| `screening.py` | 阶段一/二 | 共享：模态推断、E/P 打标、评分、否决、分级 |
| `02_validate.py` | 阶段一 1.5 | manifest 校验（jsonschema，缺失时回退最小校验） |
| `03_clean.py` | 阶段二 | 单数据集二次清洗：打分、分模态清洗(桩)、质量报告 |
| `04_screen.py` | 阶段一/二 | 批量多轮筛选：模态 -> 访问 -> 打标 -> 评分分级 |

CLI 示例：

```bash
# 检索候选
python pipeline/01_fetch.py --list
python pipeline/01_fetch.py --provider mock --query natural_scenes --out inventories/raw_candidates.json

# 校验 manifest
python pipeline/02_validate.py datasets/fmri_eeg_meg/<id>/manifest.json

# 二次清洗
python pipeline/03_clean.py --score-only datasets/fmri_eeg_meg/<id>/manifest.json
python pipeline/03_clean.py datasets/fmri_eeg_meg/<id>/manifest.json
```
