[English](README.md)

# EE608 · 有限实验预算下的激光抛光功率优化

Yi Lu · Yingjie Ma · Xinhai Liu

[项目书](docs/project.zh-CN.md) · [输入数据](data/README.zh-CN.md) · [出图 prompt](prompts/) · [定稿说明](final/README.zh-CN.md)

同一工况下手里只有三个实测点，第四次该测哪个功率？我们比较几种搜索策略（简单规则、GP-LCB/EI、两步前瞻、开局插值一次），看各自要追加几次实验才能找到实测最低分。主案例 40 kHz、125 µm，另外五个工况做对照。

**状态｜实验进行中，还没有最终结果。**

## 怎么协作

```
work/<名字>/   ← 自己的草稿区，什么都能放，只改自己的文件夹
prompts/       ← 每张图的出图 prompt（Prompt）和检查项（Check）
final/         ← 每张图一个干净脚本 + PNG/SVG + CSV，汇报只用这里的东西
```

1. 在 `work/<你的名字>/` 里随便试，经常 push。
2. 某张图能说明问题了，就提炼进 `final/`：一个脚本、对照 prompt 逐项检查，开 PR。
3. Yingjie 用 `final/` 里的图做报告。

## 直接发给 Claude Code 或 Codex

**同步进度**

> Read AGENTS.md. Pull the latest main and tell me in a few lines which figures are done, which are missing, and what changed recently.

**保存我的草稿**

> Read AGENTS.md. Commit and push everything new in my work/ folder.

**把一张图提炼成定稿**（02 换成你的图号）

> Read AGENTS.md. Promote my figure 02 from work/ to final/ following prompts/02_starts.md. Show me the plot and the check results, then open a PR.

## 环境

Python 3.12，在项目根目录：

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

## 分工

Yi Lu、Xinhai Liu：评分、搜索算法、批量实验和出图。Yingjie Ma：整合结果、核对图中数字、撰写报告和汇报 PDF。

数据来自 [Temmler (2020), Mendeley Data V1](https://doi.org/10.17632/mk4jhv3h7k.1)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
