"""Compare fixed budgets and the online stopping rule on the same 364 starts.

Run .venv/bin/python -B work/yingjie-ma/smoothing/joint_budget.py.
Fixed budgets continue the LCB path after the first stop signal. The automatic
stop result is recorded at the first signal and never revised.
"""
from itertools import combinations
from joint_search import GP_ID, LENGTHS, OUT, X, choose, kernel, np, oracle, read, save


def decision_path(reveal, start, k):
    seen = {i: reveal(i) for i in start}
    rec, incumbent = [], []
    stop = None
    while True:
        r, q, _, _, lower = choose(seen, k, GP_ID)
        rec.append(r)
        incumbent.append(min(seen, key=lambda i: seen[i][0]))
        if q is None and stop is None:
            stop = len(seen)
        if len(seen) == len(X):
            break
        candidate = min((i for i in GP_ID if i not in seen), key=lambda i: (lower[i], i))
        assert q is None or q == candidate
        seen[candidate] = reveal(candidate)
    return rec, incumbent, stop


def main():
    query = oracle()
    k = kernel(LENGTHS)
    starts = list(combinations(range(14),3))
    runs = [decision_path(query, start, k) for start in starts]
    pred = np.array([r[0] for r in runs])
    inc = np.array([r[1] for r in runs])
    stops = np.array([r[2] for r in runs])
    scores = np.array([query(i)[0] for i in GP_ID])
    j = scores.argmin()
    assert all(j not in s for s in starts)
    assert len(starts) == 364 and (inc[:,-1] == j).all()
    rows = []
    for n in [*range(3,len(X)+1),'auto']:
        idx = stops-3 if n=='auto' else n-3
        p, b = pred[np.arange(len(starts)),idx], inc[np.arange(len(starts)),idx]
        rows.append(dict(budget=n,mean_trials=float(stops.mean()) if n=='auto' else n,
                    starts=len(starts),model_hits=(p==j).sum(),exact_pct=100*(p==j).mean(),
                    within_5_pct=100*(scores[p]<=scores[j]*1.05).mean(),
                    mean_gap_nm=(scores[p]-scores[j]).mean(),
                    queried_best_pct=100*(b==j).mean(),
                    incumbent_gap_nm=(scores[b]-scores[j]).mean()))
    auto = rows[-1]
    assert auto['model_hits']==323
    if (OUT/'starts.csv').exists():
        prior = read(OUT/'starts.csv')
        assert all(int(r['stop_n'])==s and int(r['exact'])==(pr[s-3]==j)
                   for r,s,pr in zip(prior,stops,pred,strict=True))
    save('joint_budgets', rows)
    first = next(r['budget'] for r in rows[:-1] if r['exact_pct']>=90)
    print('First >=90%:',first)
    for r in rows:
        if r['budget'] in (first-1,first,first+1,8,14,20,25,'auto'):
            print(' '.join(f'{v:.4f}' if isinstance(v,float) else str(v) for v in r.values()))


if __name__=='__main__':
    main()
