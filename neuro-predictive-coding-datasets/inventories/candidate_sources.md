# 候选公开数据集清单（初筛前）

> 本清单为**待检索核实的候选**，用于阶段一“检索”的起点。入库前需逐项核实许可、版本、可及性与元数据，再写入 `datasets/<modality>/<dataset_id>/manifest.json`。
> 理论符合度标注为建议方向（对应 `criteria/selection_criteria.md` 的 E/P 标签），以二次清洗的科学筛选为准。

## fMRI / EEG / MEG

| 候选数据集 | 模态 | 刺激 / 范式 | 预测编码相关点 | 访问 |
| --- | --- | --- | --- | --- |
| Natural Scenes Dataset (NSD) | fMRI | 自然图片（>70k 响应） | E1 / E3（自然统计与高效编码） | https://naturalscenesdataset.org |
| BOLD5000 | fMRI | 自然图片 | E1 / E3 | 公开（需登记） |
| Algonauts 挑战数据集 | fMRI | 自然图片 | E1 / E3 | 公开 |
| StudyForrest | fMRI | 电影（自然叙事） | P1 / P3（层级预测） | OpenNeuro |
| Human Connectome Project (HCP) | fMRI / dMRI | 静息 + 任务 | P3（层级/连接） | 需登记 |
| OpenNeuro oddball/MMN 数据集 | EEG / MEG | oddball / MMN | P2（预测误差） | OpenNeuro |
| DEAP | EEG | 自然音乐视频 | P1（时间序列） | 公开 |
| MNE Sample（听觉/视觉 oddball） | EEG / MEG | oddball | P2 | 公开 |

## 钙成像 / 电生理

| 候选数据集 | 模态 | 刺激 / 范式 | 预测编码相关点 | 访问 |
| --- | --- | --- | --- | --- |
| Allen Brain Observatory — Visual Coding | 钙成像 | 自然图片 / 电影 | E1–E4 / P1 | Allen SDK |
| Allen Visual Behavior (de Vries 2020) | 钙成像 | 自然图片 | E1 / E3 / E4 | Allen SDK |
| Stringer 2019（小鼠 V1 自然图片） | 钙成像 | 自发 + 自然图片 | E1–E4（稀疏/去相关） | Figshare / 原论文 |
| Allen Neuropixels | 电生理 | 自然刺激 | E1 / P3 | Allen SDK |
| International Brain Lab (IBL) | 电生理 | 行为（可预测结构） | P1 / P3 | IBL 门户 |
| CRCNS 多数据集 | 电生理 | 自然刺激 / 序列 | E / P（按集筛选） | https://crcns.org |
| DANDI Archive 检索 | 电生理 / 钙成像 | 各类 | 按关键词筛选 | https://dandiarchive.org |

## 连接组 / 结构

| 候选数据集 | 模态 | 内容 | 预测编码相关点 | 访问 |
| --- | --- | --- | --- | --- |
| FlyWire / FAFB | 连接组（EM） | 果蝇全脑连接组 | P3 / P4（反馈/前馈通路） | https://flywire.ai |
| MICrONS | 连接组（EM） | 小鼠视皮层 mm³，结构与功能对齐 | P3 / P4（微环路） | https://www.microns-explorer.org |
| Allen Mouse Brain Connectivity Atlas | 连接组（示踪） | 轴突投射 | P3 / P4（层级/反馈） | Allen SDK |
| HCP / HCP-Multi | 结构 / 功能连接 | dMRI / fMRI 连接 | P3 | 需登记 |
| Macaque 皮层层级（Markov 2014 / CoCoMac） | 连接组（示踪） | 跨皮层层级连接 | P3 / P4（层流前馈/反馈） | 论文附录 / CoCoMac |
