"""Power and frequency replay on the 42 fields with 125 um spots.

Run .venv/bin/python -B work/yingjie-ma/smoothing/joint_search.py.
Default length scales are two power intervals and one frequency interval.
The example starts were selected after inspecting the 40 kHz sweep.
"""
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean,stdev
from compare import P, np, matern
from model import ROOT,read

OUT=Path(__file__).resolve().parents[1]/'out'/'joint'
OUT.mkdir(parents=True,exist_ok=True)
F=np.array([40,60,80])
X=np.array([(p,f) for f in F for p in P])
START=(4,6,8)
LENGTHS=(3.67,20.)
GP_ID=np.arange(len(X))


def save(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='') as fd:
        w=csv.DictWriter(fd,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def oracle():
    areas={(float(r['power_W']),int(r['frequency_kHz'])):r['field']
           for r in read(ROOT/'data/candidates.csv') if int(r['spot_um'])==125}
    assert len(set(areas.values()))==len(X)==42
    scans=defaultdict(list)
    for row in read(ROOT/'data/hidden_wli.csv'):
        if row['Sa_5_10_um']:
            scans[row['field']].append(1000*float(row['Sa_5_10_um']))
    def reveal(j):
        a=scans[areas[tuple(X[j])]]
        omit=[a[:k]+a[k+1:] for k in range(len(a))]
        loo=np.array([mean(v)+stdev(v) for v in omit])
        return mean(a)+stdev(a), np.sqrt((len(a)-1)*np.mean((loo-loo.mean())**2))
    return reveal


def kernel(lengths):
    z=(X-X[0])/lengths
    r=np.sqrt(5*np.sum((z[:,None,:]-z[None,:,:])**2,axis=2))
    return (1+r+r*r/3)*np.exp(-r)


def choose(seen,K,allowed):
    ids=np.array(sorted(seen))
    v,noise=np.array([seen[j] for j in ids]).T
    scale=max(1e-8,v.std())
    a=K[np.ix_(ids,ids)]+np.diag(1e-6+(noise/scale)**2)
    k=K[ids]
    w=np.linalg.solve(a,k)
    mu=v.mean()+(v-v.mean())@w
    sd=scale*np.sqrt(np.maximum(1-(k*w).sum(0),0))
    lcb=mu-2*sd
    pool=[i for i in allowed if i not in seen]
    rec=min(allowed,key=lambda i:(mu[i],i))
    q=min(pool,key=lambda i:(lcb[i],i)) if pool else None
    stop=q is None or lcb[q]>=v.min()
    return int(rec),None if stop else int(q),mu,sd,lcb


def replay(reveal,start,K,allowed=GP_ID):
    seen={j:reveal(j) for j in start}
    log=[]
    while True:
        r,q,mu,sd,lcb=choose(seen,K,allowed)
        j=min(seen,key=lambda i:seen[i][0])
        log.append(dict(n=len(seen),known=dict(seen),rec=r,q=q,best=j,mu=mu,sd=sd,lcb=lcb))
        if q is None: return log
        assert q not in seen
        seen[q]=reveal(q)


def label(q):
    if q is None: return ''
    return f'{X[q,0]:.3f} W / {X[q,1]:.0f} kHz'


def save_path(tag,log):
    rows=[]; detail=[]
    for st in log:
        n=st['n']; known=st['known']; r=st['rec']; q=st['q']; latest=list(known)[-1]
        rows.append(dict(measured=n,latest=label(latest) if n>3 else '',
            latest_J_nm=known[latest][0] if n>3 else '',recommended=label(r),
            mean_at_recommendation_nm=st['mu'][r],best_measured=label(st['best']),
            best_J_nm=known[st['best']][0],next_test=label(q),
            next_LCB_nm=st['lcb'][q] if q is not None else '',stop=int(q is None)))
        for j,x in enumerate(X):
            detail.append(dict(measured=n,power_W=x[0],frequency_kHz=int(x[1]),
                measured_J_nm=known[j][0] if j in known else '',prediction_nm=st['mu'][j],
                model_sd_nm=st['sd'][j],LCB_nm=st['lcb'][j],test_next=int(j==q),recommended=int(j==r)))
    save(tag+'_steps',rows); save(tag+'_states',detail)


def main():
    fn=oracle()
    k=kernel(LENGTHS)
    np.testing.assert_allclose(k[:14,:14],matern(P,P,3.67),atol=1e-12)
    grid=replay(fn,START,k)
    local=replay(fn,START,k,list(range(START[0],START[-1]+1)))
    save_path('joint',grid);save_path('fixed_window',local)
    assert [st['q'] for st in grid[:2]]==[20,41]
    assert [st['q'] for st in local[:2]]==[7,5]
    # No outcome is used to select the first three indices in the sensitivity or exhaustive runs.
    variants=[(ell,replay(fn,START,kernel((3.67,ell)))) for ell in (10.,20.,40.)]
    runs=[(triple,replay(fn,triple,k)) for triple in combinations(range(14),3)]
    # Score decisions and reveal the other fields only after fixing every history.
    y=np.array([fn(j)[0] for j in GP_ID])
    best=int(y.argmin())
    for mode,path in [('one',local),('joint',grid)]:
        print(mode,len(path),label(path[-1]['rec']))
    def evaluate(path):
        return dict(first_measured=next((s['n'] for s in path if best in s['known']),None),
                    first_rec=next((s['n'] for s in path if s['rec']==best),None),
                    stop_n=path[-1]['n'],final=label(path[-1]['rec']),
                    exact=int(path[-1]['rec']==best),gap_nm=y[path[-1]['rec']]-y[best])
    assert best==26 and evaluate(grid)['first_measured']==15 and evaluate(grid)['first_rec']==16
    caps=[]
    for ell,logs in variants:
        caps.append(dict(length_freq_kHz=ell,trial4=label(logs[0]['q']),trial5=label(logs[1]['q']),**evaluate(logs)))
    save('sensitivity',caps)
    starts=[dict(start=' | '.join(map(label,s)),**evaluate(path)) for s,path in runs]
    save('starts',starts)
    print('40 kHz starts',len(starts),'mean stop',np.mean([r['stop_n'] for r in starts]),
          'exact at stop',sum(r['exact'] for r in starts))
    print(caps)
    return grid,y


if __name__=='__main__':
    main()
