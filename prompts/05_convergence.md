# 05 · Convergence — how many trials does each method need?

## Prompt

Replay every method from all 364 starting triples (14 choose 3) per condition: highest-power-first, adaptive bisection, GP-Mean, GP-LCB, EI, two-step lookahead EI. Plot hit rate (best measured power found) against additional trials, and the mean relative quality gap 100·(J_rec − J*)/J* against additional trials. Mark the 90% hit-rate line. Main case first, then all six conditions.

## Check

- [ ] Same starts for every method; denominator shown (364, or 286 when starts that already contain the best are excluded — say which).
- [ ] Hits are scored only after the whole path is fixed.
- [ ] x-axis says "additional trials" (total = 3 + additional).
