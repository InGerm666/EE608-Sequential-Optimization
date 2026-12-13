# Xinhai Liu · 实验草稿

暂按图 05–07 安排个人工作。先和 Yi 核对 GP 参数、评分、平局规则和一个起点的选点结果，再批量运行。

1. [图 05](05_convergence/) 先生成起点，比较六种方法。
2. [图 06](06_interpolation/) 复用图 05 的 GP-LCB 基线，配对比较插值效果。
3. [图 07](07_sensitivity/) 固定基线，每次只改变一个参数。

从仓库根目录运行 `python work/xinhai-liu/05_convergence/starts.py`。
批量输出放在本目录的 `out/` 下，Git 会忽略。定稿前按[公共检查项](../../prompts/_common.md)核对，每张图单独开 PR。
