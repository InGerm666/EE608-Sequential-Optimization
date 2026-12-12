[English](README.md)

# 输入数据

[首页](../README.zh-CN.md) · [项目书](../docs/project.zh-CN.md)

Andre Temmler (2020). *Data for: Influence of pulse duration and pulse frequency on micro-roughness for laser micro polishing (LµP) of stainless steel AISI 410*. Mendeley Data, V1. [数据集](https://data.mendeley.com/datasets/mk4jhv3h7k/1) · [DOI](https://doi.org/10.17632/mk4jhv3h7k.1) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

保留 130724-A1 试板的 84 个加工区。它们来自 6 种频率与光斑直径组合，每种含 14 档功率。固定扫描速度 1000 mm/s、脉宽 250 ns、道间距 25 µm、扫描 1 遍。本项目对源表做了筛选、去重与重排。

| 文件 | 内容 | 使用边界 |
|---|---|---|
| [candidates.csv](candidates.csv) | 每行一个加工区，记录功率、频率、光斑等工艺参数 | 在给定工况内读取候选功率。用 `field` 关联测量表 |
| [hidden_wli.csv](hidden_wli.csv) | 588 条白光干涉扫描记录，包含 8 个空间波段的 Sa | 由回放程序持有。选点函数只接收已查询加工区的得分 |

## 如何计算一个查询的返回值

1. 用 `field` 取同一加工区的扫描记录。5–10 µm 指横向空间波长范围。读取 `Sa_5_10_um` 非空项，乘 1000 将高度单位换为 nm。
2. 计算该区均值和样本标准差，记录有效扫描数。建议按[项目书](../docs/project.zh-CN.md)的定义合成为 J。
3. 一次查询揭晓一个加工区，只计一次实验。每区有 3–7 个有效读数，本波段共 558 个。区内多次扫描无法代替独立重复加工。

`source_code` 和 `source_row` 用于追溯工作簿，选点模型不使用这两列。原工作簿中 12.4 号区重复的七条记录经比对后各保留一条。

## 可选的原表复核

日常实验直接读取两张 CSV。如需复核输入，下载 V1 工作簿，存为 `data/AISI410.xlsx`，在项目根目录运行 `python src/prepare.py`。脚本先核对 SHA-256，再重新生成两张 CSV。源工作簿不随仓库上传。
