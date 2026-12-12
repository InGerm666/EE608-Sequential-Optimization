# 02 · Starts — how do three starting powers change the prediction?

## Prompt

For the main case, take three different starting triples: low-power cluster, widely spread, high-power cluster. For each, fit a Gaussian process (Matérn 5/2, length scale 2 grid steps) to the three measured scores only. Plot the GP mean, a ±2σ band, the three measured points and the next power chosen by GP-LCB (κ = 2). Do not draw the hidden scores.

## Check

- [ ] Only the three measured points appear as data.
- [ ] The next choice is one of the 11 untested powers.
- [ ] The three panels share axes.
