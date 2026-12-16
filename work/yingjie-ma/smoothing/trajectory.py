"""Replay one search with the same scan-based GP used in recommend.py.

Run .venv/bin/python -B work/yingjie-ma/smoothing/trajectory.py from the repo root.
All choices are among 14 powers. A dense mesh is only for drawing the fitted curve.
"""
from collections import defaultdict
from statistics import mean, stdev
from pathlib import Path
import csv
import json

from recommend import np, P, K, CLASSIC, propose, best_allowed, ROOT, read
from pipeline import LENGTH, predict, matern

OUT = Path(__file__).resolve().parents[1] / 'out' / 'trajectory'
OUT.mkdir(exist_ok=True, parents=True)
X = np.linspace(P[0], P[-1], 13*64+1)
C = (40,125)


def observations():
    fields = {float(r['power_W']):r['field'] for r in read(ROOT/'data'/'candidates.csv')
              if (int(r['frequency_kHz']),int(r['spot_um']))==C}
    scans=defaultdict(list)
    for r in read(ROOT/'data'/'hidden_wli.csv'):
        if r['Sa_5_10_um']:
            scans[r['field']].append(1000*float(r['Sa_5_10_um']))
    def reveal(j):
        v=scans[fields[P[j]]]
        loo=np.array([mean(v[:k]+v[k+1:])+stdev(v[:k]+v[k+1:]) for k in range(len(v))])
        return mean(v)+stdev(v), float(np.sqrt((len(v)-1)*np.mean((loo-loo.mean())**2)))
    return reveal


def fit(history):
    ids=np.array(sorted(history))
    v,s=np.array([history[j] for j in ids]).T
    selected,lcb,scale,means,sd=propose(ids[None,:],v[None,:],s[None,:])
    r=int(selected[0])
    q=int(best_allowed(lcb,scale)[0])
    stop=lcb[0,q]>=v.min()
    mat=K[np.ix_(ids,ids)]+np.diag(1e-6+(s/scale[0,0])**2)
    alpha=np.linalg.solve(mat,v-v.mean())
    g=(P[ids],v.mean(),alpha,mat,scale.item(),LENGTH)
    m,d=predict(g,X)
    np.testing.assert_allclose(m[::64],means[0],atol=1e-8,rtol=0)
    np.testing.assert_allclose(d[::64],sd[0],atol=1e-8,rtol=0)
    assert q not in history
    return dict(n=len(ids),ids=list(history),ys=[history[j][0] for j in history],
        sigmas=[history[j][1] for j in history],r=r,q=None if stop else q,
        lcb=float(lcb[0,q]),best=int(ids[np.argmin(v)]),runner=q,
        mu=m,sd=d,center=v.mean(),alpha=alpha,inv=np.linalg.inv(mat),scale=scale.item())


def simulate(reveal):
    seen={i:reveal(i) for i in CLASSIC}
    logs=[]
    while True:
        st=fit(seen)
        logs.append(st)
        if st['q'] is None: break
        seen[st['q']]=reveal(st['q'])
    return logs


def verify(logs,truth):
    assert len(logs)==7
    assert logs[-1]['n']==9 and logs[-1]['q'] is None
    assert [s['r'] for s in logs]==[3,6,6,7,7,7,7]
    assert [s['q'] for s in logs]==[6,8,12,5,7,9,None]
    assert int(truth.argmin())==7
    source=OUT.parent/'recommendation'/'scan_example.csv'
    if source.exists():
        for st,ref in zip(logs,read(source)):
            assert st['n']==int(ref['n']) and P[st['r']]==float(ref['model_choice_W'])
            assert abs(st['mu'][st['r']*64]-float(ref['model_mean_nm']))<1e-8
            assert abs(st['lcb']-float(ref['next_LCB_nm']))<1e-8
            assert (st['q'] is None)==bool(int(ref['stop_signal']))
            if st['q'] is not None:
                assert float(ref['next_test_W'])==P[st['q']]
    for st in logs:
        prefix=dict(zip(st['ids'],zip(st['ys'],st['sigmas'])))
        other=fit(prefix)
        assert (st['q'],st['r'])==(other['q'],other['r'])
        assert np.array_equal(other['mu'],st['mu']) and np.array_equal(other['sd'],st['sd'])
        assert len(st['ids'])==len(set(st['ids']))==st['n']


def export(logs):
    records=[]; candidates=[]; packed=[]
    for st in logs:
        ids=st['ids'];r=st['r'];q=st['q'];b=st['best']
        row=dict(trials=st['n'],train_W=' '.join(f'{P[j]:.3f}' for j in ids),
                 latest_W=P[ids[-1]] if len(ids)>3 else '', latest_J_nm=st['ys'][-1] if len(ids)>3 else '',
                 recommendation_W=P[r],predicted_J_nm=st['mu'][64*r],recommendation_tested=int(r in ids),
                 best_measured_W=P[b],best_J_nm=min(st['ys']),
                 next_W='' if q is None else P[q],lowest_remaining_LCB_nm=st['lcb'],stop=int(q is None))
        records.append(row)
        for j,x in enumerate(P):
            candidates.append(dict(trials=len(ids),power_W=x,measured_J_nm=st['ys'][ids.index(j)] if j in ids else '',
                predicted_J_nm=st['mu'][j*64],sd_nm=st['sd'][j*64],
                lcb_nm='' if j in ids else st['mu'][j*64]-2*st['sd'][j*64],
                recommend=int(j==r),test_next=int(j==q)))
        packed.append(dict(ids=ids,ys=np.round(st['ys'],7).tolist(),r=r,q=q,
                lcb=round(st['lcb'],6),center=round(st['center'],9),scale=round(st['scale'],9),
                alpha=st['alpha'].round(10).tolist(),inv=st['inv'].round(11).tolist()))
    for name,rows in [('steps',records),('candidates',candidates)]:
        with (OUT/(name+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            w.writeheader();w.writerows(rows)
    payload=dict(p=P.tolist(),length=LENGTH,rounds=packed)
    (OUT/'fits.json').write_text(json.dumps(payload,separators=(',',':')))


def model():
    reveal=observations()
    queried=[]
    def audit(i):
        assert i not in queried
        queried.append(i)
        return reveal(i)
    logs=simulate(audit)
    assert queried==logs[-1]['ids']
    # Reveal the entire sweep only after every round and stop decision are frozen.
    truth=np.array([reveal(i)[0] for i in range(len(P))])
    verify(logs,truth)
    return logs,truth


if __name__=='__main__':
    logs,truth=model()
    export(logs)
    for st in logs:
        print(st['n'], 'W',P[st['r']], 'next', P[st['q']] if st['q'] is not None else 'stop',
              'limits',round((st['mu']-st['sd']).min(),2),round((st['mu']+st['sd']).max(),2))
