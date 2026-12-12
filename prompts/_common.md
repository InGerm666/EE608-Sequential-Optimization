# Common rules for every figure

## Prompt (prepend to any figure prompt)

Use only `data/candidates.csv` and `data/hidden_wli.csv`. Score of one area = mean + 1 × sample std of the valid `Sa_5_10_um` readings, in nm (multiply by 1000). Lower is better. Power grid: 14 settings, 9.125 + 1.835 i W. Main case: 40 kHz, 125 µm. All labels, titles and legends in English, with units.

## Check

- [ ] A policy only sees the power grid and the scores it already queried. Changing any unqueried score does not change its next choice.
- [ ] Interpolated (virtual) points are created once, before trial 4, from the three real starts only, then frozen. They never count as trials, hits or recommendations.
- [ ] "Additional trials" and "total trials" (= 3 + additional) are labelled clearly.
- [ ] Every compared method uses the same starts and the same budget. The denominator (number of starts) is shown.
- [ ] One number in the figure has been checked by hand against the CSV in `final/tables/`.
- [ ] Readable at slide size. English only.
