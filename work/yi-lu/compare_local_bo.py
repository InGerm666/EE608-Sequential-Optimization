"""Head-to-head: Yingjie's local Bayesian optimization vs Yi's global search.

Both use the same GP (Matern 5/2, length scale 3.67 W) and GP-LCB with
kappa = 2. They differ in two design choices, so we cross them (2 x 2):

  * search range: local (strictly inside the starting interval) or global
  * noise model:  jackknife error of each score on the GP diagonal, or none

GP-EI (global, no noise) is added as a reference. Every policy is replayed
from all 364 starting triples in each of the six conditions, sees only the
scores it has queried, and is scored only after its path is fixed.

Yingjie's GP is imported read-only from work/yingjie-ma/local_core.py.

Run from the repository root:
    .venv\\Scripts\\python.exe work\\yi-lu\\compare_local_bo.py
"""

import csv
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True               # keep teammates' folders untouched
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "work/yingjie-ma"))
from local_core import J, gpr  # noqa: E402

BUDGETS = range(4, 9)                         # total trials, as in Yingjie's replay
MAIN = (40, 125)


def load_conditions():
    """{(kHz, um): (sorted powers, {power: (J, jackknife error)})}, Yingjie's formulas."""
    meta = {}
    with open(REPO / "data/candidates.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            meta[r["field"]] = ((int(r["frequency_kHz"]), int(r["spot_um"])), float(r["power_W"]))
    scans = {}
    with open(REPO / "data/hidden_wli.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Sa_5_10_um"]:
                scans.setdefault(r["field"], []).append(1000 * float(r["Sa_5_10_um"]))
    out = {}
    for field, (cond, p) in meta.items():
        a = np.array(scans[field])
        loo = [J(np.delete(a, i)) for i in range(len(a))]
        out.setdefault(cond, {})[p] = (J(a), math.sqrt(len(a) - 1) * np.std(loo))
    return {c: (sorted(v), v) for c, v in out.items()}


def make_policy(local, noise, rule="lcb"):
    def choose(seen, powers):
        lo, hi = min(seen), max(seen)
        cand = [p for p in powers if p not in seen and (not local or lo < p < hi)]
        if not cand:
            return None
        data = seen if noise else {p: (v[0], 0.0) for p, v in seen.items()}
        mu, sd = gpr(data, cand)
        if rule == "lcb":
            return cand[int(np.argmin(mu - 2 * sd))]
        best = min(v[0] for v in data.values())                  # expected improvement
        imp = best - mu
        sd = np.maximum(sd, 1e-12)
        u = imp / sd
        cdf = 0.5 * (1 + np.vectorize(math.erf)(u / math.sqrt(2)))
        ei = imp * cdf + sd * np.exp(-0.5 * u**2) / math.sqrt(2 * math.pi)
        return cand[int(np.argmax(ei))]
    return choose


POLICIES = {
    "A  Yingjie: local + noise": make_policy(local=True, noise=True),
    "B  local, no noise": make_policy(local=True, noise=False),
    "C  global + noise": make_policy(local=False, noise=True),
    "D  Yi: global, no noise": make_policy(local=False, noise=False),
    "E  Yi: GP-EI global": make_policy(local=False, noise=False, rule="ei"),
}


def replay(start, powers, measure, policy):
    """Query order until the policy has no candidate left. Scores revealed one at a time."""
    seen = {p: measure[p] for p in start}
    path = list(start)
    while (q := policy(seen, powers)) is not None:
        path.append(q)
        seen[q] = measure[q]
    return path


def evaluate(powers, measure, policy):
    best = min(powers, key=lambda p: measure[p][0])
    jstar = measure[best][0]
    res = []
    for start in combinations(powers, 3):
        path = replay(start, powers, measure, policy)             # fixed first ...
        first = path.index(best) + 1 if best in path else math.inf   # ... then scored
        gap8 = 100 * (min(measure[p][0] for p in path[:8]) - jstar) / jstar
        res.append(dict(miss=best not in start, bracket=start[0] < best < start[-1],
                        first=first, gap8=gap8))
    return res


def rate(rows, n):
    return np.mean([r["first"] <= n for r in rows])


def main():
    conds = load_conditions()

    # Reproduce Yingjie's published hits.csv before comparing anything.
    published = [61, 133, 195, 228, 231]
    powers, measure = conds[MAIN]
    a_main = evaluate(powers, measure, POLICIES["A  Yingjie: local + noise"])
    eligible = [r for r in a_main if r["miss"] and r["bracket"]]
    ours = [sum(r["first"] <= n for r in eligible) for n in BUDGETS]
    print(f"Reproduce work/yingjie-ma/results/hits.csv (eligible {len(eligible)}): {ours} "
          f"-> {'match' if ours == published else 'MISMATCH ' + str(published)}\n")

    results = {name: {c: evaluate(*conds[c], pol) for c in conds} for name, pol in POLICIES.items()}

    print("Main case 40 kHz / 125 um: share of starts that measured the best power by total trials n")
    for label, keep in [("all 286 initial misses", lambda r: r["miss"]),
                        ("231 misses inside the starting interval", lambda r: r["miss"] and r["bracket"])]:
        print(f"  among {label}")
        print(f"  {'policy':28s}" + "".join(f"{f'n={n}':>8s}" for n in BUDGETS) + f"{'never':>8s}")
        for name in POLICIES:
            rows = [r for r in results[name][MAIN] if keep(r)]
            never = np.mean([r["first"] == math.inf for r in rows])
            print(f"  {name:28s}" + "".join(f"{rate(rows, n):8.0%}" for n in BUDGETS) + f"{never:8.0%}")

    order = sorted(conds)
    print("\nAll six conditions, all initial misses: hit rate by 8 total trials")
    print(f"{'policy':28s}" + "".join(f"{c[0]}k/{c[1]}".rjust(10) for c in order) + f"{'mean':>8s}")
    for name in POLICIES:
        vals = [rate([r for r in results[name][c] if r["miss"]], 8) for c in order]
        print(f"{name:28s}" + "".join(f"{v:10.0%}" for v in vals) + f"{np.mean(vals):8.0%}")

    print("\nAll six conditions, all initial misses: mean gap of best measured J after 8 trials (%)")
    print(f"{'policy':28s}" + "".join(f"{c[0]}k/{c[1]}".rjust(10) for c in order) + f"{'mean':>8s}")
    for name in POLICIES:
        vals = [np.mean([r["gap8"] for r in results[name][c] if r["miss"]]) for c in order]
        print(f"{name:28s}" + "".join(f"{v:10.1f}" for v in vals) + f"{np.mean(vals):8.1f}")

    print("\nShare of initial misses whose interval excludes the best power (local rules can never hit)")
    print("".join(f"{c[0]}k/{c[1]}: {np.mean([not r['bracket'] for r in results[POLICIES.__iter__().__next__()][c] if r['miss']]):.0%}   " for c in order))


if __name__ == "__main__":
    main()
