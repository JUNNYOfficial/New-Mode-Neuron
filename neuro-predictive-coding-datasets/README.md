# Neuro-predictive-coding-datasets

面向 **AI for Science（神经科学）** 的数据集仓库，以 **高效编码（Efficient Coding）** 与 **预测编码（Predictive Coding）** 理论作为筛选与清洗标准。

## 定位

- **主题**：高效编码 + 预测编码（含层级 / 反馈 / 前馈结构基础）
- **模态范围**：`fMRI / EEG / MEG`、`钙成像 / 电生理`、`连接组 / 结构`
- **核心产出**：统一元数据、可追溯的二次清洗记录、可复现的清洗流程

## 工作流程

1. **检索**：从公开仓库检索候选数据集
2. **一次清洗（初筛）**：去重 → 许可/伦理合规 → 元数据规范化
3. **二次清洗（深度清洗）**：科学筛选（E/P 打标打分）→ 数据清洗 → 质量分级 → 冻结发布

## 目录结构

```
neuro-predictive-coding-datasets/
├── README.md
├── schema/dataset.schema.json
├── criteria/selection_criteria.md
├── inventories/
├── datasets/
├── quality/
└── pipeline/
    ├── config.json
    ├── common.py
    ├── screening.py
    ├── 01_fetch.py
    ├── 02_validate.py
    ├── 03_clean.py
    ├── 04_screen.py
    ├── test_screening.py
    └── requirements.txt
```

## 快速开始

```bash
# 检索候选
python pipeline/01_fetch.py --provider openneuro --limit 100 --out inventories/raw_openneuro.json
python pipeline/01_fetch.py --provider dandi --limit 40 --out inventories/raw_dandi.json

# 多轮筛选
python pipeline/04_screen.py --input inventories/raw_openneuro.json inventories/raw_dandi.json

# 单元测试
cd pipeline && python3 -m unittest test_screening -v
```

## 许可与伦理

所有入库数据集需有明确许可并标注访问级别；人类数据需去标识且伦理合规。
