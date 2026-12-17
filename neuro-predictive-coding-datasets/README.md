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

> 详见 [criteria/selection_criteria.md](criteria/selection_criteria.md) 与 [pipeline/cleaning_pipeline.md](pipeline/cleaning_pipeline.md)。

## 目录结构

```
neuro-predictive-coding-datasets/
├── README.md                          # 本文件：定位与使用规范
├── schema/
│   └── dataset.schema.json            # 数据集统一元数据 JSON Schema
├── criteria/
│   └── selection_criteria.md          # 高效/预测编码筛选标准（E/P 标签体系）
├── pipeline/
│   ├── cleaning_pipeline.md           # 二次清洗流程设计（两阶段）
│   ├── config.json                    # 路径、E/P 标签、模态适用标准、阈值与权重
│   ├── common.py                      # 配置加载、路径解析、日志、JSON 读写
│   ├── 01_fetch.py                    # 检索候选（OpenNeuro/DANDI 已实现）
│   ├── screening.py                   # 共享：模态推断、E/P 打标、评分、否决、分级
│   ├── 02_validate.py                 # manifest 校验
│   ├── 03_clean.py                    # 单数据集二次清洗（打分/清洗桩/质量报告）
│   ├── 04_screen.py                   # 批量多轮筛选
│   ├── test_screening.py              # screening 单元测试
│   └── requirements.txt
├── inventories/
│   └── candidate_sources.md           # 检索到的候选公开数据集清单（初筛前）
├── datasets/                          # 二次清洗后的规范数据集记录
│   ├── fmri_eeg_meg/
│   ├── calcium_imaging_ephys/
│   └── connectomics_structure/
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

```bash
# 检索候选
python pipeline/01_fetch.py --list
python pipeline/01_fetch.py --provider openneuro --limit 100 --out inventories/raw_openneuro.json
python pipeline/01_fetch.py --provider dandi --limit 40 --out inventories/raw_dandi.json

# 多轮筛选
python pipeline/04_screen.py --input inventories/raw_openneuro.json inventories/raw_dandi.json

# 校验单个 manifest
python pipeline/02_validate.py datasets/fmri_eeg_meg/<id>/manifest.json

# 单数据集二次清洗
python pipeline/03_clean.py datasets/fmri_eeg_meg/<id>/manifest.json

# 单元测试
cd pipeline && python3 -m unittest test_screening -v
```

## 许可与伦理

所有入库数据集必须具有明确许可（`license` 非空）并标注访问级别（`open / registered / restricted`）。含人类被试数据的，需确认已去标识且符合伦理要求；受限数据只保留来源与获取方式说明，不托管原始文件。
