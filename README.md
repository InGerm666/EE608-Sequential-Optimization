# How many laser polishing trials are enough?

**EE 608 · Applied Modeling and Optimization** — Yi Lu · Yingjie Ma · Xinhai Liu

[Study design](docs/project.md) · [Data](data/README.md) · [Figure prompts](prompts/) · [Final figures](final/README.md) · [中文版](README.zh-CN.md)

With three measured laser powers on one surface, which power should we test next? We compare search strategies (simple rules, Gaussian-process LCB/EI, lookahead, one-time interpolation) on 84 measured areas from a public stainless steel data set: six operating conditions × 14 power settings. The question: how many extra trials does each strategy need to find the best measured power?

**Status** — Experiments in progress. No final results yet.

## How we work

```
work/<name>/   ← your scratch code and drafts. Anything goes. Only you edit it.
prompts/       ← what each figure must show (Prompt) and what must be true (Check)
final/         ← one clean script per figure + its PNG/SVG + CSV. This is what the slides use.
```

1. Experiment freely in `work/<your-name>/` and push often.
2. When a figure makes the point, promote it: one script in `final/code/`, checked against its prompt, via a pull request.
3. Yingjie builds the slides from `final/`.

## Paste one of these into Claude Code or Codex

**Catch up**

```text
Read AGENTS.md. Pull the latest main and tell me in a few lines which figures are done, which are missing, and what changed recently.
```

**Save my work**

```text
Read AGENTS.md. Commit and push everything new in my work/ folder.
```

**Promote a figure** (change 02 to your figure number)

```text
Read AGENTS.md. Promote my figure 02 from work/ to final/ following prompts/02_starts.md. Show me the plot and the check results, then open a PR.
```

## Setup

Python 3.12, from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Team

Yi Lu and Xinhai Liu: scoring, search algorithms, batch experiments and figures. Yingjie Ma: integrating results, checking claims against the figures, report and slides.

## Data credit

Adapted from [Andre Temmler, Mendeley Data, V1 (2020)](https://doi.org/10.17632/mk4jhv3h7k.1), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [data notes](data/README.md).
