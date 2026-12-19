# 二次清洗流程设计

清洗分两阶段：**一次清洗（初筛）** 与 **二次清洗（深度清洗）**，状态推进 `raw → ingested → cleaned → verified`。

## 阶段一：一次清洗（初筛）

| 步骤 | 动作 |
| --- | --- |
| 1.1 检索 | 从 OpenNeuro / DANDI / Allen / CRCNS 等检索候选 |
| 1.2 去重 | 按 alias / DOI / URL 归一化去重 |
| 1.3 合规 | 过滤许可不明确、伦理不合规数据 |
| 1.4 规范化 | 统一字段取值，补全 metadata |
| 1.5 校验 | 用 schema 校验 manifest |

## 阶段二：二次清洗（深度清洗）

| 步骤 | 动作 |
| --- | --- |
| 2.1 科学筛选 | 按 E/P 标准打标、计算 conformance_score、一票否决 |
| 2.2 数据清洗 | 分模态：fMRI 去噪/配准、EEG/MEG ICA、电生理 spike QC、钙成像 ΔF/F |
| 2.3 去标识 | 人类数据去标识 |
| 2.4 标准化 | 统一采样率/坐标/命名，生成 checksum |
| 2.5 质量分级 | 生成 quality/<id>.md |
| 2.6 冻结发布 | 状态置 verified |

## 代码骨架

| 脚本 | 说明 |
| --- | --- |
| `config.json` | 路径、E/P 标签、模态适用标准、阈值与权重 |
| `common.py` | 配置加载、路径解析、日志、JSON 读写 |
| `01_fetch.py` | 检索候选（OpenNeuro/DANDI 已实现） |
| `screening.py` | 模态推断、E/P 打标、评分、否决、分级 |
| `02_validate.py` | manifest 校验 |
| `03_clean.py` | 单数据集二次清洗 |
| `04_screen.py` | 批量多轮筛选 |
| `test_screening.py` | screening 单元测试 |
