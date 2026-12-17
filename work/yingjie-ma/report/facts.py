"""Recompute the report tables and audit sequential decisions with the team replay code.
Needs work/xinhai-liu/out/experiments/paths.csv: run work/xinhai-liu/04_algorithms/run_batch.py first (about 1-3 min).
Writes facts.json next to this file. Run:  python work/yingjie-ma/report/facts.py"""
import csv, json, sys
from collections import defaultdict
from math import comb, ceil
from pathlib import Path
import numpy as np

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[2]
X = ROOT / "work/xinhai-liu"
sys.path[:0] = [str(X / "04_algorithms"), str(X / "03_simulation"), str(ROOT / "work/yingjie-ma")]
from run_batch import measurements, CONDITIONS, EXAMPLE, STARTS
from policies import METHODS, Setting, make_policy, posterior, ei
from replay import GRID, replay

F = {}
data = measurements(1)
GRID = tuple(GRID)
F["grid_W"] = list(GRID)
F["conditions"] = [list(c) for c in CONDITIONS]

# ---- scores
scans = defaultdict(list)
for r in csv.DictReader((ROOT / "data/hidden_wli.csv").open(encoding="utf-8-sig")):
    if r["Sa_5_10_um"]:
        scans[int(r["field"])].append(float(r["Sa_5_10_um"]) * 1000)
raw_rows = sum(1 for _ in csv.DictReader((ROOT / "data/hidden_wli.csv").open(encoding="utf-8-sig")))
F["raw_scan_rows"] = raw_rows
F["valid_readings"] = sum(len(v) for v in scans.values())
F["areas"] = len(scans)
F["readings_per_area_min_max"] = [min(map(len, scans.values())), max(map(len, scans.values()))]
sweeps = {}
for c in CONDITIONS:
    rows = []
    for p in GRID:
        rd = data[c][p]
        a = np.array(scans[rd.field])
        rows.append(dict(power=p, field=rd.field, n=len(a), mean=float(a.mean()), sd=float(a.std(ddof=1)),
                         J=rd.score_nm, se=rd.se_nm))
    sweeps[f"{c[0]}/{c[1]}"] = rows
F["sweeps"] = sweeps
F["optimum"] = {k: min(v, key=lambda r: r["J"]) for k, v in sweeps.items()}
F["optimum_index"] = {k: int(np.argmin([r["J"] for r in v])) for k, v in sweeps.items()}

# ---- paths
H = defaultdict(list)      # config -> first-hit total trials, in condition order x start order
G8 = defaultdict(list)     # config -> gap at eight total trials (gap_5)
batch = X / "out/experiments/paths.csv"
if not batch.is_file():
    sys.exit("Run python work/xinhai-liu/04_algorithms/run_batch.py from the project root first.")
for r in csv.DictReader(batch.open()):
    if float(r["lam"]) != 1:
        continue
    k = (r["method"], float(r["kappa"]), float(r["length"]), float(r["weight"]))
    # Paired comparisons require the same condition and opening order in every run.
    ci, si = divmod(len(H[k]), len(STARTS))
    condition = (int(r["frequency_kHz"]), int(r["spot_um"]))
    opening = tuple(map(float, r["path_W"].split()[:3]))
    if condition != CONDITIONS[ci] or opening != STARTS[si]:
        raise ValueError(f"Unexpected replay order at {condition}, {opening}")
    H[k].append(int(r["first_hit_extra"]) + 3)
    G8[k].append(float(r["gap_5_pct"]))
N = 6 * 364
assert all(len(v) == N for v in H.values())
F["N_starts"] = N
F["starts_per_sweep"] = comb(14, 3)
F["need_90_pooled"] = ceil(.9 * N)
F["need_90_sweep"] = ceil(.9 * 364)

def b90(t):
    t = np.sort(np.asarray(t)); return int(t[ceil(.9 * len(t)) - 1])

def summary(k):
    t = np.array(H[k]).reshape(6, 364)
    g = np.array(G8[k])
    return dict(
        hits_by_trial={b: int((t <= b).sum()) for b in range(3, 15)},
        pct_by_trial={b: round(100 * float((t <= b).mean()), 2) for b in range(3, 15)},
        b90_pooled=b90(t.ravel()), b90_by_sweep=[b90(r) for r in t], b90_all=max(b90(r) for r in t),
        hits8_by_sweep=(t <= 8).sum(axis=1).tolist(),
        worst8_pct=round(100 * float((t <= 8).mean(axis=1).min()), 2),
        mean_gap8_pct=round(float(g.mean()), 3), misses8=int((g > 0).sum()),
        mean_gap8_of_misses=round(float(g[g > 0].mean()), 2) if (g > 0).any() else 0,
        max_gap8=round(float(g.max()), 2), mean_trials_to_hit=round(float(t.mean()), 3))

ref = {m: summary((m, 2.0, 2.0, 0.0)) for m in METHODS}
F["reference"] = ref
F["initial_hits"] = ref["GP-LCB"]["hits_by_trial"][3]
F["initial_misses"] = N - F["initial_hits"]
F["variants"] = {
    "kappa": {str(v): summary(("GP-LCB", float(v), 2.0, 0.0)) for v in (0, 1, 2, 4)},
    "length": {str(v): summary(("GP-LCB", 2.0, float(v), 0.0)) for v in (1, 2, 4)},
    "weight": {str(v): summary(("GP-LCB", 2.0, 2.0, float(v))) for v in (0, .1, .25, .5)},
}
a = np.array(H[("GP-LCB", 2.0, 2.0, 0.0)]) <= 8
b = np.array(H[("GP-Mean", 2.0, 2.0, 0.0)]) <= 8
F["lcb_vs_mean_at8"] = dict(lcb_only=int((a & ~b).sum()), mean_only=int((b & ~a).sum()), net=int(a.sum() - b.sum()))
# misses among starts that did not contain the optimum
t = np.array(H[("GP-LCB", 2.0, 2.0, 0.0)])
F["lcb_recovered_of_initial_misses_at8"] = [int(((t > 3) & (t <= 8)).sum()), int((t > 3).sum())]
# interpolation paired, main case
tw = np.array(H[("GP-LCB", 2.0, 2.0, .25)]).reshape(6, 364); t0 = t.reshape(6, 364)
F["interp_paired"] = {f"{c[0]}/{c[1]}": dict(slower=int((tw[i] > t0[i]).sum()), faster=int((tw[i] < t0[i]).sum()),
                      tied=int((tw[i] == t0[i]).sum()), mean_delta=round(float((tw[i] - t0[i]).mean()), 3))
                      for i, c in enumerate(CONDITIONS)}

# ---- example A, all six policies
sweepA = data[(40, 125)]
ex = {}
for m in METHODS:
    path = replay(sweepA, EXAMPLE, make_policy(GRID, Setting(m)), 11)
    ex[m] = dict(path=list(path), J=[round(sweepA[p].score_nm, 4) for p in path],
                 hit_trial=path.index(F["optimum"]["40/125"]["power"]) + 1)
F["example_A"] = ex
# trial-4 table
seen = {p: (sweepA[p].score_nm, sweepA[p].se_nm) for p in EXAMPLE}
idx = {p: i for i, p in enumerate(GRID)}
def table(seen):
    rem = [p for p in GRID if p not in seen]
    y, e = np.array(list(seen.values())).T
    mu, cov = posterior([idx[p] for p in seen], y, e, [idx[p] for p in rem], 2, None)
    sd = np.sqrt(np.maximum(np.diag(cov), 0)); E = ei(mu, sd, y.min())
    return [dict(power=p, mu=round(float(m_), 4), sd=round(float(s), 4), lcb=round(float(m_ - 2 * s), 4),
                 ei=round(float(v), 4)) for p, m_, s, v in zip(rem, mu, sd, E)]
F["trial4_table"] = table(seen)
seen4 = dict(seen); seen4[20.135] = (sweepA[20.135].score_nm, sweepA[20.135].se_nm)
F["trial5_table"] = table(seen4)

# ---- local and full-grid search from the team's paired replays
with (X / "08_local_global/08_local_global.csv").open() as stream:
    rows = list(csv.DictReader(stream))

def pick(subset, tb):
    return [r for r in rows if r["subset"] == subset and int(r["total_budget"]) == tb]
F["local_global_all_at8"] = {f'{r["frequency_kHz"]}/{r["spot_um"]}': dict(local=int(r["local_hits"]), glob=int(r["global_hits"]),
                              ceiling=int(r["reachable"]), best_W=float(r["best_W"])) for r in pick("all", 8)}
for sub in ("bracketed_miss", "excluded", "initial_miss"):
    for tb in (6, 8, 14):
        rr = pick(sub, tb)
        F[f"lg_{sub}_at{tb}"] = dict(starts=sum(int(r["starts"]) for r in rr), local=sum(int(r["local_hits"]) for r in rr),
                                     glob=sum(int(r["global_hits"]) for r in rr))
F["local_ceiling_pooled"] = sum(int(r["reachable"]) for r in pick("all", 8))
F["local_all_by_trial"] = {tb: sum(int(r["local_hits"]) for r in pick("all", tb)) for tb in range(3, 15)}
F["global_all_by_trial"] = {tb: sum(int(r["global_hits"]) for r in pick("all", tb)) for tb in range(3, 15)}

# ---- numerical conditioning of the GP system on example A after 3 and 8 trials (with / without diagonal)
from policies import kernel
def cond(pows):
    x = [idx[p] for p in pows]; y = np.array([sweepA[p].score_nm for p in pows]); e = np.array([sweepA[p].se_nm for p in pows])
    K = kernel(x, x, 2); d = max(y.std(), 1e-8)
    return dict(n=len(pows), cond_K=float(np.linalg.cond(K)), cond_A=float(np.linalg.cond(K + np.diag((e / d) ** 2 + 1e-6))),
                min_eig_K=float(np.linalg.eigvalsh(K).min()))
F["conditioning"] = [cond(ex["GP-LCB"]["path"][:n]) for n in (3, 8, 14)]

# ---- noise term off: same GP-LCB, jackknife errors replaced by zero
from replay import Reading
t_nf = []
for c in CONDITIONS:
    sw = {p: Reading(r.field, r.score_nm, 0.0) for p, r in data[c].items()}
    best = min(sw, key=lambda p: sw[p].score_nm)
    for s in STARTS:
        path = replay(sw, s, make_policy(GRID, Setting()), 11)
        t_nf.append(max(3, path.index(best) + 1))
t_nf = np.array(t_nf).reshape(6, 364)
F["noise_free_lcb"] = dict(hits_by_trial={b: int((t_nf <= b).sum()) for b in range(3, 15)},
                           hits8_by_sweep=(t_nf <= 8).sum(axis=1).tolist(), b90_pooled=b90(t_nf.ravel()),
                           b90_by_sweep=[b90(r) for r in t_nf], worst8_pct=round(100 * float((t_nf <= 8).mean(axis=1).min()), 2))

# ---- score-weight robustness and runner-up margins
F["best_power_by_lambda"] = {}
for lam in (0, .5, 1, 2):
    d = measurements(lam)
    F["best_power_by_lambda"][str(lam)] = [min(d[c], key=lambda p: d[c][p].score_nm) for c in CONDITIONS]
F["runner_up_margin_nm"] = {}
for k, v in sweeps.items():
    js = sorted(r["J"] for r in v)
    F["runner_up_margin_nm"][k] = round(js[1] - js[0], 3)

# ---- per-sweep hit counts by trial for the six reference rules (for figures)
F["ref_hits_by_sweep_by_trial"] = {
    m: [[int((row <= b).sum()) for b in range(3, 15)] for row in np.array(H[(m, 2.0, 2.0, 0.0)]).reshape(6, 364)]
    for m in METHODS}

# ---- stop when min untested LCB >= best measured score
stop_t, stop_hit, cmax = [], [], 0.0
for c in CONDITIONS:
    sw = data[c]
    best = min(sw, key=lambda p: sw[p].score_nm)
    xs_all = {p: i for i, p in enumerate(GRID)}
    for s in STARTS:
        log = {}
        def rec(trial, powers, mu, sd, crit, chosen, log=log):
            log[trial] = float(np.min(crit))          # trial = index of the trial about to be run
        path = replay(sw, s, make_policy(GRID, Setting(), rec), 11)
        scores = [sw[p].score_nm for p in path]
        T = 14
        for t in range(3, 14):                        # after t trials, decide whether to run trial t+1
            if log[t + 1] >= min(scores[:t]):
                T = t; break
        stop_t.append(T); stop_hit.append(best in path[:T])
        for t in range(3, 15):
            x = [xs_all[p] for p in path[:t]]; y = np.array(scores[:t]); e = np.array([sw[p].se_nm for p in path[:t]])
            cmax = max(cmax, float(np.linalg.cond(kernel(x, x, 2) + np.diag((e / max(y.std(), 1e-8)) ** 2 + 1e-6))))
stop_t = np.array(stop_t).reshape(6, 364); stop_hit = np.array(stop_hit).reshape(6, 364)
F["stop_rule"] = dict(mean_trials=round(float(stop_t.mean()), 3), mean_by_sweep=[round(float(v), 2) for v in stop_t.mean(axis=1)],
                            hits=int(stop_hit.sum()), hits_by_sweep=stop_hit.sum(axis=1).tolist())
F["stop_rule"].update(min_trials=int(stop_t.min()), max_trials=int(stop_t.max()), above_eight=int((stop_t > 8).sum()))
F["cond_max_over_paths_3_to_14"] = round(cmax, 1)
F["cond_full_grid_by_sweep"] = []
for c in CONDITIONS:
    sw = data[c]; x = list(range(14)); y = np.array([sw[p].score_nm for p in GRID]); e = np.array([sw[p].se_nm for p in GRID])
    F["cond_full_grid_by_sweep"].append(round(float(np.linalg.cond(kernel(x, x, 2) + np.diag((e / y.std()) ** 2 + 1e-6))), 1))
    F.setdefault("cond_full_grid_K_only", []).append(round(float(np.linalg.cond(kernel(x, x, 2))), 1))

# Test the next decision after replacing all hidden observations at each prefix.
checks = 0
for sweep in data.values():
    for method in METHODS:
        for start in STARTS:
            path = replay(sweep, start, make_policy(GRID, Setting(method)), 11)
            for n in range(3, 14):
                altered = {p: r if p in path[:n] else Reading(r.field, p + 200, 99)
                           for p, r in sweep.items()}
                again = replay(altered, start, make_policy(GRID, Setting(method)), n - 2)
                if again != path[:n + 1]:
                    raise ValueError((method, start, n, again, path[:n + 1]))
                checks += 1
F["hidden_label_checks"] = checks

out = Path(__file__).with_name("facts.json")
out.write_text(json.dumps(F, indent=1, allow_nan=False) + "\n")
print("wrote", out)
for m in METHODS:
    s = ref[m]
    print(f"{m:14s} hits4-9 {[s['hits_by_trial'][b] for b in range(4,10)]} B90 {s['b90_pooled']} by sweep {s['b90_by_sweep']} all {s['b90_all']}"
          f" hits8/sweep {s['hits8_by_sweep']} worst {s['worst8_pct']} gap {s['mean_gap8_pct']} misses {s['misses8']} ({s['mean_gap8_of_misses']}, max {s['max_gap8']})")
for fam, d in F["variants"].items():
    for v, s in d.items():
        print(f"{fam}={v:5s} hits5-9 {[s['hits_by_trial'][b] for b in range(5,10)]} B90 {s['b90_pooled']} all {s['b90_all']} by sweep {s['b90_by_sweep']} worst8 {s['worst8_pct']}")
print("LCB vs Mean @8", F["lcb_vs_mean_at8"], "recovered", F["lcb_recovered_of_initial_misses_at8"])
print("interp", F["interp_paired"])
for m in METHODS:
    print(m, ex[m]["path"][3:8], ex[m]["J"][3:8], "hit at", ex[m]["hit_trial"])
print("trial4", [r for r in F["trial4_table"] if r["power"] in (16.465, 18.3, 20.135, 21.97, 32.98, 25.64)])
print("trial5 top", sorted(F["trial5_table"], key=lambda r: r["lcb"])[:2])
print("optima", {k: (v["power"], round(v["J"], 2)) for k, v in F["optimum"].items()}, F["optimum_index"])
print("local/global @8", F["local_global_all_at8"])
print({k: v for k, v in F.items() if k.startswith("lg_") or k.startswith("local_") or k.startswith("global_")})
print("cond", F["conditioning"])
print("noise-free LCB", F["noise_free_lcb"])
print("best power by lambda", F["best_power_by_lambda"])
print("runner-up margins", F["runner_up_margin_nm"])
print("stop rule", F["stop_rule"])
print("cond max", F["cond_max_over_paths_3_to_14"], F["cond_full_grid_by_sweep"], F["cond_full_grid_K_only"])
print(F["raw_scan_rows"], F["valid_readings"], F["areas"], F["readings_per_area_min_max"], F["initial_hits"], F["initial_misses"], F["need_90_pooled"], F["need_90_sweep"])
