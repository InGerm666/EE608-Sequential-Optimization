# Final report

**[Download the 20-slide deck (PDF)](slides/EE608_final_presentation.pdf)** · [Editable PowerPoint](slides/EE608_final_presentation.pptx) · [Deck source](../work/yingjie-ma/deck/README.md) · [Results table](../work/xinhai-liu/09_performance/09_performance.csv) · [中文版](../README.zh-CN.md)

The deck, its PDF export and the [page 9 preview](slides/trial-updates.png) are in `slides/`. Edit the `.pptx` directly in PowerPoint and export the PDF, or change the generator in [`work/yingjie-ma/deck/`](../work/yingjie-ma/deck/README.md) and run `python final/slides/build.py --pdf`. The [numerical results](../work/yingjie-ma/report/facts.json) and the figure code stay in `work/yingjie-ma/report/`. The separate `code/`, `figures/` and `tables/` directories were reserved for the original [figure specifications](../prompts/README.md).

## EE 608 slide order

| Section | Slides | Focus |
|---|---:|---|
| Title | 1 | Title, full names and a working GitHub link |
| Contributions | 1 | Each person's completed work, with links to relevant evidence where useful |
| Problem description | 1 | Experimental cost and the next decision in plain English |
| Optimization model | 1 | Objective, budget, constraints and rationale |
| Proposed solution | Up to 5 | Feasibility, existence, convexity, numerical solution and decision rules |
| Validation | Up to 5 | Data, replay design, at least two methods, parameter variation and convergence |
| Key insights | Up to 3 | What changes decisions and when simple methods compete |
| Major conclusions | 2 | Viability, limitations and unexpected results |
| Future work | 1 | Independent repeated trials and validation on new surfaces |
