# Neuro-predictive-coding-datasets

面向 **AI for Science（神经科学）** 的数据集仓库，以 **高效编码（Efficient Coding）** 与 **预测编码（Predictive Coding）** 理论作为筛选与清洗标准，收集、规范化并维护可用于验证 / 训练相关模型的公开神经科学数据集。

## 定位

- **主题**：高效编码 + 预测编码（含其层级 / 反馈 / 前馈结构基础）。
- **模态范围**：`fMRI / EEG / MEG`、`钙成像 / 电生理`、`连接组 / 结构`。
- **核心产出**：统一元数据（manifest）、可追溯的二次清洗记录、可复现的清洗流程。

## 工作流程（与“检索 → 二次清洗”对应）

1. **检索**：从公开仓库检索候选数据集，记入原始清单 `inventories/`。
2. **一次清洗（初筛）**：去重 → 许可 / 伦理合规过滤 → 格式与元数据规范化 → 进入 `raw` 状态。
3. **二次清洗（深度清洗）**：科学筛选（按 E/P 标准打标打分）→ 数据清洗（伪迹 / 坏段 / 去标识）→ 质量分级 → 进入 `verified` 状态并冻结发布。

> 详见 [criteria/selection\_criteria.md](criteria/selection_criteria.md) 与 [pipeline/cleaning\_pipeline.md](pipeline/cleaning_pipeline.md)。

## 目录结构

```
neuro-predictive-coding-datasets/
├── README.md                          # 本文件：定位与使用规范
├── schema/
│   └── dataset.schema.json            # 数据集统一元数据 JSON Schema
├── criteria/
│   └── selection_criteria.md          # 高效/预测编码筛选标准（E/P 标签体系）
├── pipeline/
│   └── cleaning_pipeline.md           # 二次清洗流程设计（两阶段）
├── inventories/
│   └── candidate_sources.md           # 检索到的候选公开数据集清单（初筛前）
├── datasets/                          # 二次清洗后的规范数据集记录
│   ├── fmri_eeg_meg/
│   ├── calcium_imaging_ephys/
│   └── connectomics_structure/
│       └── <dataset_id>/
│           ├── manifest.json          # 该数据集的元数据（符合 schema）
│           └── README.md              # 清洗说明与使用方式
└── quality/                           # 每个数据集的质量报告与符合度评分
```

## 元数据核心字段

每个数据集对应一个 `manifest.json`，字段由 [schema/dataset.schema.json](schema/dataset.schema.json) 约束，关键字段包括：

- 标识与来源：`dataset_id`、`source`（URL / DOI / 仓库名）
- 模态与对象：`modality`、`species`、`brain_region`、`hierarchy`
- 刺激与范式：`stimuli.type`、`stimuli.temporal_structure`
- 神经数据规模：`neural_data.type`、`n_subjects`、`n_sessions`、`n_units_channels`
- **理论符合度**：`pc_criteria.efficient_coding`（E1–E4）、`pc_criteria.predictive_coding`（P1–P5）、`pc_criteria.conformance_score`
- 清洗与质量：`cleaning_status`、`quality_report`

## 快速开始

1. **新增候选数据集**：在 `inventories/candidate_sources.md` 登记来源与初步标签。
2. **入库**：经一次清洗后，在对应模态目录下创建 `manifest.json`，用 `schema/dataset.schema.json` 校验。
3. **二次清洗**：按 `criteria/selection_criteria.md` 打 E/P 标签与评分，执行 `pipeline/cleaning_pipeline.md` 中的数据清洗步骤，输出质量报告到 `quality/`。
4. **状态推进**：`raw → ingested → cleaned → verified`。

## 许可与伦理

所有入库数据集必须具有明确许可（`license` 非空）并标注访问级别（`open / registered / restricted`）。含人类被试数据的，需确认已去标识且符合伦理要求；受限数据只保留来源与获取方式说明，不托管原始文件。
