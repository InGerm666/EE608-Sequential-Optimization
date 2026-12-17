# 有限实验预算下的激光抛光参数序贯优化

EE 608 · Yi Lu、Yingjie Ma、Xinhai Liu

**[阅读 20 页英文报告](final/slides/EE608_final_presentation.pdf)** · [可编辑 PowerPoint](final/slides/EE608_final_presentation.pptx) · [策略对比表](work/xinhai-liu/09_performance/09_performance.csv) · [复现步骤](work/yingjie-ma/report/README.md) · [English](README.md)

每次实验都要抛光并扫描一块新区域。已经测了三个功率后，下一次选在哪里？我们在六个工况下分别枚举 364 种三点开局，比较六种策略需要多少次实验才能找到该工况下得分最低的实测功率。

## 主要结论

六种参考策略中，**达到总体 90% 命中率的最低预算是 8 次，包含起始 3 次和追加 5 次**。五种策略并列达到这个目标。进一步按工况检查，只有 GP-LCB 在第 8 次时六个工况的命中率都超过了 90%。

- 2,184 个开局中有 468 个已经包含最优点。其余 1,716 个开局中，GP-LCB 找回了 1,683 个。合计命中 2,151 个，命中率为 98.49%。
- 同一批数据上，把长度尺度从两档改为四档后，总体达标预算降到 7 次。这个调参结果还需要独立样件验证。
- 每个工况单独比较 14 档功率。表面得分为同一区域 5–10 µm 波段粗糙度的均值加样本标准差，越低越好。所有记录来自同一块钢板。

## 逐轮选点示例

在 40 kHz、125 µm 工况下，初始功率为 10.960、12.795 和 14.630 W。每轮对未测功率计算预测均值减去两倍模型标准差，选择该值最低的功率，实测后再拟合。最终推荐已测功率中得分最低的一档。

![第 4 次至第 8 次的模型更新和实测结果](final/slides/trial-updates.png)

这条轨迹在第 8 次测到 21.970 W。第 20 页的 21.265 W 来自另一组五点拟合，尚无该功率的实测结果。

## 代码与数据

[数据说明](data/README.zh-CN.md) · [起点与选点](work/yi-lu/) · [回放与策略](work/xinhai-liu/04_algorithms/) · [可行域分析](work/yingjie-ma/LOCAL_BO.md) · [报告数值](work/yingjie-ma/report/facts.json)

## 怎么协作

[原始项目书](docs/project.zh-CN.md)与[出图要求](prompts/README.md)保留研究设计过程。组员在各自的工作目录中维护实验代码，正式报告见本页顶部。[协作说明](AGENTS.md)记录分工与提交流程。

数据改编自 Andre Temmler (2020)，[Mendeley Data V1](https://doi.org/10.17632/mk4jhv3h7k.1)，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。
