# One question, one figure, one pull request

![Claim an issue, submit the plot with the code and CSV, then check the evidence for the slide.](docs/figure-workflow.png)

## Give your agent one task

Work in your own clone with your own GitHub account. Yi and Xinhai can each pick any available figure. Yingjie uses the reviewed plots to write the report.

**If a figure issue is open**, paste this into Codex or Claude Code.

```text
Read AGENTS.md. Claim one ready figure issue for me. Build and test the plot, then push a branch and open one PR with the English figure first, its code and source CSV. Show me the plot, one finding and the PR link. Leave it unmerged.
```

For a specific issue, replace “one ready figure issue” with its GitHub issue number. Figure numbers and issue numbers are independent.

**If the queue is empty**, agree on a figure number in the group chat. Change 02 below to that number.

```text
Read AGENTS.md. Build Figure 02 from final/README.md locally. Show me the English plot, one finding, code, CSV and rerun command. Do not assign, post, commit or push anything.
```

## Pick a question

[Unassigned issues](https://github.com/InGerm666/EE608-Sequential-Optimization/issues?q=is%3Aissue%20is%3Aopen%20no%3Aassignee) · [Open pull requests](https://github.com/InGerm666/EE608-Sequential-Optimization/pulls) · [Figure specifications](final/README.md)

If a question is missing, check for an existing issue or pull request first. Each link below opens a **draft** issue form. You decide whether to submit it.

| Figure | Question | Draft |
|---|---|---|
| 01 · Response | Where does increasing power stop helping? | [Draft 01](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2001%20-%20Measured%20response%20across%20six%20conditions) |
| 02 · Starts | How do three starting powers change the prediction? | [Draft 02](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2002%20-%20Starting%20powers%20and%20GP%20predictions) |
| 03 · Selection | Why did the policy choose the fourth power? | [Draft 03](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2003%20-%20Choosing%20the%20fourth%20power) |
| 04 · Update | How does the new measurement change the fifth choice? | [Draft 04](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2004%20-%20Updating%20the%20model%20after%20one%20query) |
| 05 · Convergence | How many trials does each policy need? | [Draft 05](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2005%20-%20Hit%20rate%20and%20quality%20gap%20by%20budget) |
| 06 · Interpolation | Does interpolating once before trial four save trials? | [Draft 06](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2006%20-%20One-time%20interpolation%20before%20trial%20four) |
| 07 · Sensitivity | Which conclusions change with the model settings? | [Draft 07](https://github.com/InGerm666/EE608-Sequential-Optimization/issues/new?template=task.md&title=Figure%2007%20-%20Sensitivity%20to%20model%20settings) |

## Review the picture

Open the PR. Can you tell what changed, by how much and under which conditions? Reproduce one plotted number from the CSV and check that the tests pass. Request a correction if needed. After review, merge and use the verified figure in the slides. A short caption and one limitation are enough for this handoff.
