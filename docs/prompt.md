# Prompt used with AI tools

[Home](../README.md) · [Original proposal](project.md)

We used agentic AI tools to generate and run the large-scale replay code and to draw figures. The prompt below was prepended to every figure request. It fixes the data, the score and the power grid, so that every generated script works from the same definitions.

> Use only `data/candidates.csv` and `data/hidden_wli.csv`. Score of one area = mean + 1 × sample std of the valid `Sa_5_10_um` readings, in nm (multiply by 1000). Lower is better. Power grid: 14 settings, 9.125 + 1.835 i W. Main case: 40 kHz, 125 µm. All labels, titles and legends in English, with units.
