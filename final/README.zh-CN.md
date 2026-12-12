[English](README.md)

# 正式交付清单与上传路径

[首页](../README.zh-CN.md) · [项目书](../docs/project.zh-CN.md)

这里只放能支撑结论的图。草稿留在 `work/<名字>/`。

## 一张图 = 三个同名文件

| 文件 | 内容 |
|---|---|
| `code/NN_name.py` | 独立脚本，只读 `data/`，在根目录运行 `python final/code/NN_name.py` |
| `figures/NN_name.png` + `.svg` | 脚本生成的英文图 |
| `tables/NN_name.csv` | 图里画的数字，由脚本生成 |

每张图要画什么、要满足什么，见 [prompts/](../prompts/)。图通过 PR 进入 `final/`，PR 里写清检查结果。七张图：01 response、02 starts、03 selection、04 update、05 convergence、06 interpolation、07 sensitivity。

## 提交前核对

- [ ] 从同一版本的输入与代码重新生成结果，图表可以追溯至运行批次和数据行。
- [ ] 所有方法的预算及起点口径一致。插值仅在第 4 次实验前进行一次，后续虚拟点的位置和得分固定。虚拟点未计入实验次数，未测标签没有参与选点。
- [ ] 推荐功率对应原始实测加工区。区分主案例、其他工况以及尚未验证的 FFF 应用。
- [ ] 课堂报告依次包含标题 1 页、分工 1 页、问题 1 页、模型 1 页、求解最多 5 页、验证最多 5 页、洞见最多 3 页、主要结论 2 页、未来工作 1 页。
- [ ] 核对 GitHub 链接和三人实际贡献。将一位组员的名和姓写入 `final/slides/<first-name>_<last-name>-Project.pdf`，全组向课程平台提交一次该 PDF。
