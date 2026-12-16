"""Replay different starts without giving the policies the grid minimum.

Run from the repo root with .venv/bin/python -B work/yingjie-ma/smoothing/starting_points.py.
The local policy only searches the initial interval. A separate practical policy
uses a two-query local start when the middle J is smallest, then reopens the grid.
"""
from itertools import combinations
from online import FULL, CONDITIONS, P, load, np, NOISE, refit, predict, save

STARTS = tuple(combinations(FULL, 3))


def replay(start, reveal, mode):
    a, b, c = start
    seen = {i:float(reveal(i)) for i in start}
    valley = seen[b] < min(seen[a], seen[c])
    while len(seen) < len(P):
        local = mode=='local' or (mode=='two_then_full' and valley and len(seen)<5)
        pool = np.array([j for j in range(a+1,c) if j not in seen], dtype=int)
        if mode=='local' and not len(pool):
            break
        _, gp, q, _, _, _ = refit(seen, NOISE)
        if local and len(pool):
            mu, sd = predict(gp, P[pool])
            lcb = mu - 2*sd
            q = pool[np.flatnonzero(lcb <= lcb.min()+1e-12*gp[4])[0]]
        assert q not in seen
        seen[q] = float(reveal(q))
    return tuple(seen)


def summary(sample, key):
    first = np.array([r[key] for r in sample])
    counts = [(first <= n).sum() for n in range(12)]
    b90 = next((n for n,hits in enumerate(counts) if hits >= .90*len(first)),None)
    return dict(n=len(first),extra90=b90 if b90 is not None else '',
                total90=b90+3 if b90 is not None else '',
                mean_extra_if_all_hit=first.mean() if max(first)<=11 else '',
                **{f'hits_plus_{n}':cnt for n,cnt in enumerate(counts)},
                **{f'pct_plus_{n}':100*cnt/len(first) for n,cnt in enumerate(counts)})


def evaluate():
    records=[]
    for (freq,spot),y in zip(CONDITIONS,load()):
        paths = [(s, {m:replay(s, y.__getitem__, m) for m in ('global','local','two_then_full')})
                 for s in STARTS]
        # Only the evaluator uses the target and labels for unqueried powers.
        target = y.argmin()
        assert (y==y.min()).sum()==1
        for (a,b,c),routes in paths:
            position = ('hit' if target in (a,b,c) else 'left' if c<target else
                        'right' if a>target else 'covers')
            trend = ('middle_best' if y[b]<min(y[a],y[c]) else
                     'descending' if y[a]>y[b]>y[c] else 'other')
            extra = {m:max(0,route.index(target)-2) if target in route else 99
                     for m,route in routes.items()}
            assert (extra['local'] == 99) == (position in ('left','right'))
            records.append(dict(freq_kHz=freq,spot_um=spot,start_W=' '.join(f'{P[j]:.3f}' for j in (a,b,c)),
                         position=position, trend=trend, equally_spaced_five=(b-a==c-b==2),
                         **extra))
    assert len(records)==2184
    assert sum(0<r['global']<=5 for r in records)==1645
    assert sum(r['position']=='hit' for r in records)==468
    save('starts_detail',[{k:('unreachable' if v==99 else v) for k,v in r.items()} for r in records])
    rows=[]
    for label,subset in [('all',records)]+[(f'{f}_{d}',[r for r in records if (r['freq_kHz'],r['spot_um'])==(f,d)]) for f,d in CONDITIONS]:
        groups = {
            'all':subset,
            'not_hit':[r for r in subset if r['position']!='hit'],
            **{s:[r for r in subset if r['position']==s] for s in ('left','right','covers','hit')},
            **{s:[r for r in subset if r['trend']==s] for s in ('descending','middle_best')},
            'left_descending':[r for r in subset if r['position']=='left' and r['trend']=='descending'],
            'covers_middle_best':[r for r in subset if r['position']=='covers' and r['trend']=='middle_best'],
            'middle_best_not_hit':[r for r in subset if r['position']!='hit' and r['trend']=='middle_best'],
            'five_window_covers':[r for r in subset if r['position']=='covers' and r['equally_spaced_five']],
            'five_window_middle':[r for r in subset if r['trend']=='middle_best' and r['equally_spaced_five']],
        }
        for group,rs in groups.items():
            if not rs:
                continue
            for m in ('global','local','two_then_full'):
                rows.append(dict(condition=label,group=group,policy=m,**summary(rs,m)))
    save('starting_points',rows)


if __name__=='__main__':
    evaluate()
