"""Eight distinct queries on the 42-pair grid. Run from the project root.

.venv/bin/python -B work/yingjie-ma/smoothing/eight_trials.py

Exploratory analysis of an inspected grid. The matched starts are not independent
surfaces. A second query of the same (power, frequency) is forbidden: the table
contains only one processed field per pair. No repeat scores are simulated.
"""
import csv
from itertools import combinations, permutations
from collections import Counter
from joint_compare import FIRST, CELLS, LENGTHS, P, X, np, kernel, oracle, label, REPORT
from joint_search import choose, OUT

DEST=OUT/'eight'
DEST.mkdir(exist_ok=True)
SIZE=len(P)
K=kernel(LENGTHS)


def write(name, rows):
    with (DEST/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def query_schedule(start, a, b, measure):
    """A and B are the two previously unobserved frequency rows, in test order."""
    observed={}
    def once(j):
        j=int(j)
        if j in observed:
            raise ValueError('This parameter pair has already been processed.')
        observed[j]=measure(j)
    assert len(set(int(i)//SIZE for i in start))==1
    assert len({int(start[0])//SIZE,a,b})==3
    for j in start:
        once(j)
    for edge in [0,SIZE-1]:
        once(a*SIZE+edge)
    side=min([0,SIZE-1],key=lambda col:observed[a*SIZE+col][0])
    once(b*SIZE+side)
    inward=1 if side==0 else SIZE-2
    # Check the more promising frequency first, then make a matched comparison.
    for row in sorted([a,b],key=lambda row:observed[row*SIZE+side][0]):
        once(row*SIZE+inward)
    assert len(observed)==8
    return np.array(list(observed)), np.array(list(observed.values()))


def model_pick(ids,values):
    seq=np.argsort(ids,axis=1)
    idx=np.take_along_axis(ids,seq,axis=1)
    y=np.take_along_axis(values[:,:,0],seq,axis=1)
    noise=np.take_along_axis(values[:,:,1],seq,axis=1)
    center=y.mean(1,keepdims=True)
    scale=y.std(1,keepdims=True).clip(1.e-8)
    matrix=K[idx[:,:,None],idx[:,None,:]]+np.eye(idx.shape[1])*((noise/scale)**2+1e-6)[:,:,None]
    weights=np.linalg.solve(matrix,K[idx])
    means=center+np.einsum('bi,bij->bj',y-center,weights)
    return means.argmin(1)


def matched_schedule(start, measure, edge):
    """Screen all frequencies at a common edge, then compare the best two one step in."""
    assert edge in (0, SIZE - 1)
    seen = {}
    def ensure(j):
        if j not in seen:
            seen[j] = measure(j)
        return seen[j][0]
    for j in start:
        ensure(j)
    anchors = [row * SIZE + edge for row in range(3)]
    ranked = sorted(anchors, key=ensure)
    for j in ranked[:2]:
        ensure(j + (1 if edge == 0 else -1))
    assert 5 <= len(seen) <= 8
    return tuple(seen), tuple(seen.values())


def check_matched(lookup):
    """Replay all triples, including mixed-frequency openings, without padding short runs."""
    starts = np.array(list(combinations(range(len(CELLS)), 3)))
    groups = starts // SIZE
    sample = np.flatnonzero((starts == [4, 6, 8]).all(1))[0]
    summary, trace = [], []
    for edge in (SIZE - 1, 0):
        histories = [matched_schedule(s, lookup, edge) for s in starts]
        totals = np.array([len(h[0]) for h in histories])
        picks = np.empty(len(starts), dtype=int)
        measured = np.empty_like(picks)
        for t in np.unique(totals):
            which = np.flatnonzero(totals == t)
            ids = np.array([histories[i][0] for i in which])
            values = np.array([histories[i][1] for i in which])
            assert (np.diff(np.sort(ids, axis=1), axis=1) > 0).all()
            picks[which] = model_pick(ids, values)
            measured[which] = ids[np.arange(len(ids)), values[:, :, 0].argmin(1)]
            for q in which[::101]:
                prior = dict(zip(*histories[q]))
                assert choose(prior, K, CELLS)[0] == picks[q]
        # Score only after the schedule and final recommendation are fixed.
        y = np.array([lookup(j)[0] for j in CELLS])
        winner = y.argmin()
        masks = {str(40 + 20*r) + 'k': (groups == r).all(1) for r in range(3)}
        masks['all_triples'] = np.ones(len(starts), bool)
        for opening, mask in masks.items():
            for subset in ('all', 'initial_miss'):
                ok = mask.copy()
                if subset == 'initial_miss':
                    ok &= ~(starts == winner).any(1)
                gap = y[picks[ok]] - y.min()
                summary.append(dict(anchor_W=P[edge], opening=opening, subset=subset,
                    n=int(ok.sum()), mean_total=totals[ok].mean(), max_total=totals[ok].max(),
                    finished_early=int((totals[ok] < 8).sum()),
                    measured_hits=int((measured[ok] == winner).sum()),
                    model_hits=int((gap == 0).sum()), model_exact_pct=100*np.mean(gap == 0),
                    model_within_5_pct=100*np.mean(gap <= .05*y.min())))
        if edge == SIZE - 1:
            seen = {}
            for j, v in zip(*histories[sample]):
                seen[j] = v
                pick = choose(seen, K, CELLS)[0] if len(seen) >= 3 else None
                trace.append(dict(trial=len(seen),power_W=X[j,0],frequency_kHz=int(X[j,1]),
                    score_nm=v[0],scan_jackknife_nm=v[1],recommendation=label(pick)))
    write('matched_stats', summary)
    write('matched_example', trace)


def main():
    get=oracle()
    # Cache fields for replay. Each policy only sees its selected fields via lookup.
    cached={j:get(j) for j in CELLS}
    def lookup(j):
        return cached[j]
    check_matched(lookup)
    records=[]
    for opening,a,b in permutations(range(3)):
        histories=[query_schedule(start+SIZE*opening,a,b,lookup) for start in FIRST]
        ids=np.stack([h[0] for h in histories])
        values=np.stack([h[1] for h in histories])
        assert np.all(np.diff(np.sort(ids,axis=1),axis=1)>0)
        for t in range(3,9):
            subset=ids[:,:t]; field=values[:,:t]
            picks=model_pick(subset,field)
            incumbent=subset[np.arange(len(FIRST)),field[:,:,0].argmin(1)]
            for i in range(0,len(FIRST),29):
                # Recompute from a redacted prefix with the reference implementation.
                prior={j:lookup(j) for j in subset[i]}
                assert choose(prior,K,CELLS)[0]==picks[i]
            records.append((opening,a,b,t,subset,picks,incumbent))
    # Only the evaluator can rank the 42 fields.
    y=np.array([get(j)[0] for j in CELLS])
    winner=y.argmin()
    summary=[]; paths=[]; trace=[]
    for opening,a,b,t,ids,picks,incumbent in records:
        meta=dict(start_kHz=40+20*opening,first_new_kHz=40+20*a,second_new_kHz=40+20*b)
        for name,ok in [('all',np.ones(len(ids),bool)),('initial_miss',~(ids[:,:3]==winner).any(1))]:
            gap=y[picks[ok]]-y.min()
            best=y[incumbent[ok]]-y.min()
            suffixes=Counter(tuple(v) for v in ids[ok,3:])
            summary.append(dict(**meta,group=name,total=t,n=int(ok.sum()),
                distinct_followups=len(suffixes),model_hits=int((gap==0).sum()),
                model_exact_pct=100*np.mean(gap==0),model_within_5_pct=100*np.mean(gap<=.05*y.min()),
                mean_model_gap_nm=gap.mean(),measured_hits=int((best==0).sum()),
                measured_within_5_pct=100*np.mean(best<=.05*y.min())))
        if (opening,a,b)==(0,1,2):
            for i,s in enumerate(ids):
                paths.append(dict(start=i,total=t,queries=' | '.join(map(label,s)),
                       measured_best=label(incumbent[i]),recommendation=label(picks[i]),
                       model_gap_nm=y[picks[i]]-y.min()))
            example=int(np.flatnonzero((ids[:,:3]==[4,6,8]).all(1))[0])
            for j in (ids[example] if t==3 else [ids[example,-1]]):
                trace.append(dict(trial=len(trace)+1,power_W=X[j,0],frequency_kHz=int(X[j,1]),
                    score_nm=y[j],scan_jackknife_nm=get(j)[1],recommendation=label(picks[example]) if len(trace)>=2 else ''))
    write('stats',summary);write('prefixes',paths);write('example',trace)
    with (REPORT/'budgets.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['opening']=='40k' and int(r['total'])==8
              and r['method'] in ('LCB-2','edges-nearest','high')]
    compare=[]
    for r in rows:
        compare.append(dict(policy=r['method'],n=r['n'],model_exact_pct=r['exact_pct'],
                       model_within_5_pct=r['near_pct'],measured_exact_pct=r['best_measured_pct']))
    for r in summary:
        if r['total']==8 and r['group']=='all' and r['start_kHz']==40:
            compare.append(dict(policy='transfer-edge-'+str(r['first_new_kHz']),n=r['n'],
                    model_exact_pct=r['model_exact_pct'],model_within_5_pct=r['model_within_5_pct'],
                    measured_exact_pct=100*r['measured_hits']/r['n']))
    write('compare',compare)
    print('Checked 2184 histories at 6 budgets. All eight query pairs distinct in every run.')


if __name__=='__main__':
    main()
