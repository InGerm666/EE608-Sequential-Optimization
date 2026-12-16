"""Run from the repo root with .venv/bin/python -B work/yingjie-ma/smoothing/compare.py.

Keep the original discrete search and stopping rule. Only vary how the observed
scores are smoothed at the continuous refinement stage. Noise levels in nm are
sensitivity assumptions, not estimates of process variation.
"""
import csv
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out' / 'smoothing'
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE.parent / 'continuous'))
for var in ('VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[var] = '1'
os.environ.update(MPLBACKEND='Agg', MPLCONFIGDIR=str(OUT / 'mpl'))

import numpy as np
from pipeline import (CLASSIC, FULL, CONDITIONS, LENGTH, P, STEP, SUB, load,
                      matern, search, predict, fit, bracket)
from masks import BITS, HIDDEN, SIZE, POOL, replay

SD = (0, 1, 2, 5, 10)
GRID = np.linspace(P[0], P[-1], (len(P)-1)*SUB + 1)
BASIS = matern(P, GRID, LENGTH)
K = BASIS[:, ::SUB]


def save(name, rows):
    with (OUT / (name + '.csv')).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def GP(ids, observed, noise):
    """Matérn 5/2. Center, scale, and fit from the supplied observations only."""
    center = observed.mean()
    scale = max(observed.std(), 1e-8)
    system = K[np.ix_(ids, ids)] + np.eye(len(ids)) * (1e-6 + (noise / scale)**2)
    weights = np.zeros(len(P))
    weights[ids] = np.linalg.solve(system, observed - center)
    return center, weights


def minimize(weights, left=0, right=len(P)-1):
    """Compare all intervals on the original fine mesh and refine its lowest point."""
    a, b = left*SUB, right*SUB
    values = weights @ BASIS[:, a:b+1]
    row = np.arange(len(weights))
    j = values.argmin(axis=1)
    x = GRID[a+j].copy()
    k = row[(j>0) & (j<b-a)]
    lower, middle, upper = (values[k, j[k]+offset] for offset in (-1,0,1))
    curvature = lower + upper - 2*middle
    shift = np.divide(lower-upper, curvature, out=np.zeros_like(lower), where=curvature>0)
    x[k] += STEP/(2*SUB)*np.clip(shift, -1, 1)
    refined = np.einsum('ij,ji->i', weights, matern(P, x, LENGTH))
    base = values[row, j]
    return np.where(refined <= base, x, GRID[a+j]), np.minimum(refined, base)


def case_study(data):
    y = data[0]
    order, t, _ = search(CLASSIC, FULL, y.__getitem__)
    assert t == len(order) == 9
    local = bracket(0, order, data)[1]
    tests = np.array(sorted(set(FULL) - set(order)))
    rows, points = [], []
    for label, ids in [('full', np.array(sorted(order))), ('local', np.array(local))]:
        lo, hi = (0,len(P)-1) if label=='full' else (ids[0],ids[-1])
        for s in SD:
            center, w = GP(ids, y[ids], s)
            x, v = minimize(w[None, :], lo, hi)
            pred = center + w @ K
            if s == 0:
                original = fit(dict(zip(ids, y[ids])))
                np.testing.assert_allclose(pred, predict(original, P)[0], atol=1e-9, rtol=0)
                reference = 20.916312334 if label=='full' else 21.357777798
                assert abs(x[0] - reference) < 1e-6
            row = dict(fit=label,sd_nm=s,measured=len(ids),candidate_W=x[0],
                       min_mean_nm=center+v[0],train_max_error_nm=max(abs(pred[ids]-y[ids])),
                       test_mae_nm='',interior_mae_nm='')
            if label=='full':
                interior = tests[(tests>ids[0]) & (tests<ids[-1])]
                row.update(test_mae_nm=abs(pred[tests]-y[tests]).mean(),
                           interior_mae_nm=abs(pred[interior]-y[interior]).mean())
            rows.append(row)
            for i in range(lo,hi+1):
                role = 'train' if i in ids else 'interior' if ids[0]<i<ids[-1] else 'exterior'
                points.append(dict(fit=label,sd_nm=s,power_W=P[i],role=role,measured_nm=y[i],
                                   predicted_nm=pred[i],error_nm=pred[i]-y[i]))
    save('case', rows)
    save('points', points)
    return rows


def evaluate(data):
    """Use identical histories, six reserved powers, and one extra check per method."""
    reserved = HIDDEN[np.arange(POOL)//SIZE]
    by_condition = []
    for c,(freq,spot) in enumerate(CONDITIONS):
        y = data[c]
        known, incumbents, _, _ = replay(y)
        best = incumbents[known]
        states, index = np.unique(known, return_inverse=True)
        sets = [np.flatnonzero(state & BITS) for state in states]
        assert not np.any(reserved & ((known[:,None] & BITS)!=0))
        assert np.all(reserved.sum(1)==6)
        # Freeze predictions and select the reserved power nearest the minimizer.
        for s in SD:
            fits = [GP(ids, y[ids], s) for ids in sets]
            centers = np.array([v[0] for v in fits])
            weights = np.stack([v[1] for v in fits])
            pred = (centers[:,None] + weights @ K)[index]
            x = np.concatenate([minimize(weights[i:i+32])[0]
                                for i in range(0,len(weights),32)])[index]
            q = np.where(reserved, abs(P-x[:,None]).round(10), np.inf).argmin(1)
            assert reserved[np.arange(POOL),q].all()
            if s==0:
                original_q = q
            # Only the evaluator now accesses reserved scores.
            val = np.minimum(y[best], y[q])
            exact = val == y.min()
            hidden_best = reserved[:,y.argmin()]
            assert not np.any(hidden_best & (y[best]==y.min()))
            errors = np.abs(pred-y)[reserved]
            by_condition.append(dict(frequency_kHz=freq,spot_um=spot,sd_nm=s,
                histories=POOL,already_best=int((y[best]==y.min()).sum()),
                mae_nm=errors.mean(),exact=int(exact.sum()),hit_pct=100*exact.mean(),
                n_hidden_best=int(hidden_best.sum()),hits_hidden_best=int(exact[hidden_best].sum()),
                miss_gap_nm=(val-y.min()).mean(),changed=int((q!=original_q).sum())))
        print(freq,spot,'done',len(sets),'distinct observed sets',flush=True)
    save('per_condition', by_condition)
    totals = []
    for s in SD:
        rows = [r for r in by_condition if r['sd_nm']==s]
        def total(k):
            return sum(r[k] for r in rows)
        n = total('histories')
        assert n==310464 and total('already_best')==176404 and total('n_hidden_best')==129360
        if s==0:
            assert total('exact')==268125 and total('hits_hidden_best')==91721
        totals.append(dict(sd_nm=s,histories=n,mae_nm=total('mae_nm')/len(rows),
            exact=total('exact'),hit_pct=100*total('exact')/n,n_hidden_best=total('n_hidden_best'),
            hits_hidden_best=total('hits_hidden_best'),
            hidden_hit_pct=100*total('hits_hidden_best')/total('n_hidden_best'),
            mean_gap_nm=total('miss_gap_nm')/len(rows),changed=total('changed')))
    save('replay', totals)
    return totals


if __name__ == '__main__':
    data = load()
    case_study(data)
    evaluate(data)
