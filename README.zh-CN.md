[English](README.md) · [GitHub 协作流程](CONTRIBUTING.md)

# EE608 · 有限实验预算下的激光抛光功率优化

Yi Lu · Yingjie Ma · Xinhai Liu

**项目状态｜研究设计阶段，正式实验尚未开始。** 早期代码、图表和数字只用于演示流程。所有算法排名、推荐功率和实验次数都要在正式回放后重新计算、复核。当前没有最终结果。

[项目书](docs/project.zh-CN.md) · [输入数据](data/README.zh-CN.md) · [交付清单与上传目录](final/README.zh-CN.md)

## 从一张图开始

![认领一张图，同一次提交附上代码和 CSV，复核图中的数字后再做汇报。](docs/figure-workflow.png)

先[选一个研究问题](CONTRIBUTING.md#pick-a-question)，再把下面任意一句发给 Codex 或 Claude Code。图号对应交付清单，Issue 编号由 GitHub 分配。

**还没有 Issue，先看图**

> 按 AGENTS.md 在本地做第 02 号图。先给我看英文图和一句发现，再给代码、CSV 和复现命令。不要提交或上传。

**已有可认领的 Issue，直接交付**

> 按 AGENTS.md 帮我认领一个可做的图表 Issue。完成实验和测试后把英文图、代码和 CSV 一起推到任务分支，开一个 PR，把图放最上面。发我图、一句发现和 PR 链接，先不合并。

## 要解决的问题

同一工况下，手里只有三个实测点，第四次该测哪个功率？我们将用高斯过程回归预测未测档的得分和不确定度，每轮只揭晓一个真实结果，再更新模型。最终要回答两个问题。

1. 给定实验预算，推荐哪一档**已经实测过的功率**？对应哪个加工区，表面得分是多少？
2. 在相同三点开局下，哪种策略能用更少的追加实验找到该工况的实测最低分？只在第 4 次实验前用初始三点做一次插值，能否进一步节省实验？

主案例固定 **40 kHz、125 µm**。另外五个工况分别做对照，检验结论能否迁移。每个工况独立选功率。

## 三人怎么分工

| 成员 | 职责 |
|---|---|
| Yi Lu、Xinhai Liu | 两人共同完成全表穷举、优化算法设计与实现、批量对比实验、结果复核和全部图表制作。 |
| Yingjie Ma | 整合实验结果和图表，撰写报告，制作最终汇报 PDF。 |

## 第一轮怎么接上

1. **统一一个开局。** 建议先用 40 kHz、125 µm 下的 10.960、12.795、14.630 W。两位算法负责人共用同一个评分定义和查询接口。只给策略三档实测值及候选功率列表，完整答案留在评分端。
2. **先跑通一条轨迹。** 对剩余 11 档记录测前评分，选出第 4 档并揭晓实测值，再记录更新后的 GPR 和第 5 次建议。两人互查选点与评分代码，确认替换隐藏标签不会改变当轮选择。Yingjie 同步用该轨迹核对报告中的方法说明。
3. **扩展到批量实验。** 先比较简单搜索、GP-Mean、GP-LCB，再扩展到 EI、前瞻和插值。每种配置在相同的六个工况、每个工况 364 种开局上回放。Yi 与 Xinhai 共同复核图表后，按[交付清单](final/README.zh-CN.md)交给 Yingjie。

## 文件放哪里

| 路径 | 用途 |
|---|---|
| [docs/project.zh-CN.md](docs/project.zh-CN.md) | 研究动机、数学模型、实验设计和待验证假设 |
| [data/](data/) | 两张公开输入表及字段说明 |
| [src/](src/) | 包含原始数据提取脚本和选点函数可见的实验记录。正式算法由小组实现 |
| `runs/<run_id>/` | 各自在本地生成的完整轨迹、批量图片和临时版本，Git 默认忽略 |
| [final/](final/README.zh-CN.md) | 复核后的结果表、正式图和汇报 PDF，按交付清单归档 |

## 开始准备

两张输入 CSV 已在仓库内，可以直接读取。建议使用 Python 3.12。在项目根目录建立环境。

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
~~~

现有测试检查原始数据和查询记录。完整防泄漏测试将在实现策略后补充。正式实现时同步更新依赖和运行命令。数据来自 [Temmler (2020), Mendeley Data V1](https://data.mendeley.com/datasets/mk4jhv3h7k/1)，原数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
