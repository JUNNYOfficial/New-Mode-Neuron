# Neuro-predictive-coding-datasets

> English | 中文

A dataset repository for **AI for Science (neuroscience)**, built around the **Efficient Coding** and **Predictive Coding** theories.

面向 **AI for Science（神经科学）** 的数据集仓库，围绕 **高效编码（Efficient Coding）** 与 **预测编码（Predictive Coding）** 理论构建。

## Positioning · 定位

- **Theme · 主题**: Efficient Coding + Predictive Coding (including hierarchical / feedback / feedforward structure)
  高效编码 + 预测编码（含层级 / 反馈 / 前馈结构基础）
- **Modalities · 模态范围**: `fMRI / EEG / MEG`, `calcium imaging / electrophysiology`, `connectomics / structure`
  `fMRI / EEG / MEG`、`钙成像 / 电生理`、`连接组 / 结构`
- **Outputs · 核心产出**: unified metadata, traceable secondary-cleaning records, reproducible cleaning pipeline
  统一元数据、可追溯的二次清洗记录、可复现的清洗流程

## Workflow · 工作流程

1. **Retrieve · 检索**: fetch candidate datasets from public repositories
   从公开仓库检索候选数据集
2. **Primary cleaning (screening) · 一次清洗（初筛）**: deduplicate → license/ethics compliance → metadata normalization
   去重 → 许可 / 伦理合规 → 元数据规范化
3. **Secondary cleaning (deep) · 二次清洗（深度清洗）**: scientific screening (E/P tagging & scoring) → data cleaning → quality grading → freeze & publish
   科学筛选（E/P 打标打分）→ 数据清洗 → 质量分级 → 冻结发布

## Directory Structure · 目录结构

```
neuro-predictive-coding-datasets/
├── README.md                          # this file / 本文件
├── schema/
│   └── dataset.schema.json            # unified metadata schema / 统一元数据 schema
├── criteria/
│   └── selection_criteria.md          # E/P screening criteria / 高效·预测编码筛选标准
├── inventories/                       # retrieved & screened candidates / 检索与筛选产物
│   ├── candidate_sources.md
│   ├── raw_openneuro.json
│   ├── raw_dandi.json
│   ├── screen_round1_modality.json
│   ├── screen_round2_access.json
│   ├── screen_round3_tagged.json
│   ├── screen_round4_ranked.json
│   └── screening_summary.md
└── pipeline/
    ├── config.json                    # paths, criteria, thresholds / 路径·标准·阈值
    ├── common.py                      # config / logging / IO / 配置·日志·读写
    ├── screening.py                   # modality & E/P tagging, scoring / 模态·打标·评分
    ├── 01_fetch.py                    # retrieve candidates / 检索候选
    ├── 02_validate.py                 # validate manifest / 校验 manifest
    ├── 03_clean.py                    # per-dataset deep cleaning / 单数据集二次清洗
    ├── 04_screen.py                   # batch multi-round screening / 批量多轮筛选
    ├── test_screening.py              # unit tests / 单元测试
    ├── requirements.txt
    └── cleaning_pipeline.md           # cleaning pipeline design / 清洗流程设计
```

> `datasets/` and `quality/` are generated at runtime by `03_clean.py` and are not committed yet.
> `datasets/` 与 `quality/` 由 `03_clean.py` 运行时生成，当前未提交。

## Quick Start · 快速开始

```bash
# Retrieve candidates / 检索候选
python pipeline/01_fetch.py --provider openneuro --limit 100 --out inventories/raw_openneuro.json
python pipeline/01_fetch.py --provider dandi --limit 40 --out inventories/raw_dandi.json

# Multi-round screening / 多轮筛选
python pipeline/04_screen.py --input inventories/raw_openneuro.json inventories/raw_dandi.json

# Validate a manifest / 校验单个 manifest
python pipeline/02_validate.py datasets/fmri_eeg_meg/<id>/manifest.json

# Deep-clean a single dataset / 单数据集二次清洗
python pipeline/03_clean.py datasets/fmri_eeg_meg/<id>/manifest.json

# Unit tests / 单元测试
cd pipeline && python3 -m unittest test_screening -v
```

## License & Ethics · 许可与伦理

All ingested datasets must have a clear license and an access level (`open / registered / restricted`). Human-subject data must be de-identified and ethically compliant; restricted data keeps only the source and access instructions, not the raw files.

所有入库数据集需有明确许可并标注访问级别（`open / registered / restricted`）。含人类被试数据需去标识且伦理合规；受限数据只保留来源与获取方式说明，不托管原始文件。
