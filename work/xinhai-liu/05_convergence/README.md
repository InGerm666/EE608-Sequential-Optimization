# 05 | How many trials does each policy need?

[Figure requirements](../../../prompts/05_convergence.md)

- [x] Verify that all six conditions share the same power grid and generate the 364 starting triples.
- [x] Run all triples for 40 kHz and 125 micrometers first, then repeat for the remaining five conditions.
- [x] Compare highest-power-first, adaptive bisection, GP-Mean, GP-LCB, EI, and two-step lookahead EI on identical starts and budgets.
- [x] Give each policy access only to scores it has queried. Evaluate hits after fixing each search path.
- [x] Plot hit rate and mean relative quality gap over 0 to 11 additional trials. Mark the 90% hit-rate threshold.

[Draft results and reproduction steps](../04_algorithms/README.md)
