# EE 608 report review

[Read the current 20-page PDF](Yingjie_Ma-Project.pdf) · [Main LaTeX file](../../work/yingjie-ma/report/Yingjie_Ma-Project.tex) · [Analysis and figure sources](../../work/yingjie-ma/report/README.md)

Yingjie integrates the report. Yi and Xinhai each edit one shared LaTeX file and open a separate pull request against `main`. The PDF on `main` reflects the last integrated build.

## Slide 10 · Yi Lu

Please revise [10_conditions.tex](10_conditions.tex) to draw one conclusion across all six conditions. Compare the score at maximum power with the minimum in each sweep. Explain why the 40 kHz, 125 µm case is informative and what we can infer when the best setting lies near the upper limit. Discuss what further measurements could establish about deterioration beyond the tested range. Clearly distinguish observations from hypotheses.

Check [the recorded scans](../../data/README.md) and [the score calculations](../../work/yingjie-ma/report/facts.py). The six sweeps share a plate and a finite power range.

## Slide 12 · Xinhai Liu

Please revise [12_policies.tex](12_policies.tex) to recommend a policy under a stated trial budget. Explain the five-way tie at the pooled threshold and how a fixed budget or a requirement for each condition could affect the choice. Use the matched starts to discuss when high-power search is competitive and what the comparison between GP-Mean and GP-LCB suggests about exploration.

Check [the replay results](../../work/xinhai-liu/09_performance/09_performance.csv) and slides 13–16. Distinguish what the results show from possible explanations. Keep the recommendation specific to the tested policies and conditions.

## Preview and propose a change

1. Start from an updated `main` and create your own branch, for example `yi/slide-10` or `xinhai/slide-12`.
2. Edit your assigned file. Keep your conclusion on the slide. Put supporting evidence and any limitations in the PR description. A short LaTeX comment is useful if a calculation needs clarification.
3. From the repository root, run the following command with Python 3, Tectonic, Arial and Georgia installed. The first build may download TeX packages. The math font and plots are in the repository.

```sh
python3 final/slides/build.py
```

4. Check your page in [the local report folder](../../work/yingjie-ma/report/) for clipping and verify the numbers. The preview is called `Yingjie_Ma-Project.pdf` and Git ignores it. Commit your assigned source file using your own Git identity. Push your branch and open a PR for Yingjie. Include a screenshot if helpful.
5. After both reviews, Yingjie runs `python3 final/slides/build.py --publish`, checks all 20 pages, and commits the updated PDF. This command only copies the PDF locally. It does not push or submit the assignment.

## Prompt for a teammate's agent

> Read final/slides/README.md and identify my assigned slide from my Git identity. Review the measurements or replay results behind the slide. Help me evaluate the evidence, write one defensible conclusion in English and state its limitations. Edit only my assigned slide source on my branch. Build a local preview and check the layout. Show me the changed page, supporting calculation and proposed PR summary for review. Leave the tracked PDF and merge to Yingjie.
