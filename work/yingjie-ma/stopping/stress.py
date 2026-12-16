"""Paired stress tests. Noise is added to a field score, with no physical calibration."""
import argparse
from time import perf_counter, sleep
from collections import defaultdict
import resource
import numpy as np
from model import CONDITIONS, DEFAULT, N, STARTS, OUT, read, save, load, simulate
from search import TOLS, apply_rule

SIGMAS=(0, .25, .5, 1, 2)
FROZEN=('gp_stop','simple_stop','GP8','suffix1','suffix2','suffix3')
SEED=6081412
BATCH=10
# This guard was added after inspecting an endpoint failure. Keep it exploratory.
GUARD='high:suffix:4:2'


def count(y,order,obs,again,t,repeat):
    # The recommendation can see observed scores only. The evaluator uses y afterwards.
    idx=np.arange(len(t))
    active=np.arange(order.shape[1])<t[:,None]
    v=np.where(active,obs,np.inf)
    first=v.min(axis=1)
    top1=np.where(v==first[:,None],order,N).min(1)
    if repeat:
        v[order==top1[:,None]]=np.inf
        second=v.min(axis=1)
        top2=np.where(v==second[:,None],order,N).min(1)
        a=(first+again[idx,top1])/2
        b=(second+again[idx,top2])/2
        rec=np.where((a<b) | ((a==b) & (top1<top2)),top1,top2)
    else:
        rec=top1
    assert ((order==rec[:,None]) & active).any(1).all()
    visited=(active & (order==np.argmin(y))).any(1)
    gap=(y[rec]/y.min()-1)*100
    return np.array([len(t),t.sum()+2*int(repeat)*len(t),visited.sum(),
                     (rec==y.argmin()).sum(),(gap<=5+1e-10).sum(),gap.sum(),
                     (gap>20).sum()],dtype=float)


def rows_for_panel(held,y,policies,reps):
    freq,spot=CONDITIONS[held]
    rules=defaultdict(list)
    for tol in TOLS:
        for family in FROZEN:
            key=policies[freq,spot,tol,family]
            rules[key.split(':')[0]].append((tol,family,key))
        rules['high'].append((tol,'guard_after_review',GUARD))
    results=[]
    for sigma in SIGMAS:
        totals=defaultdict(lambda:np.zeros(7))
        trials=reps if sigma else 1
        for begin in range(0,trials,BATCH):
            size=min(BATCH,trials-begin)
            starts=np.tile(STARTS,(size,1))
            # Generate one block per replicate to keep results invariant to batch size.
            noise=np.stack([np.random.default_rng([SEED,held,i]).normal(size=(2,len(STARTS),N))
                            for i in range(begin,begin+size)])
            obs=y+sigma*noise[:,0].reshape(-1,N)
            again=y+sigma*noise[:,1].reshape(-1,N)
            for model,items in rules.items():
                sim=simulate(model,starts,lambda r,q:obs[r,q])
                order,v,_=sim
                done={}
                for tol,family,key in items:
                    stop=apply_rule(key,tol,sim)
                    for repeat in (False,True):
                        label=family+('_plus2' if repeat else '')
                        cache=(stop.tobytes(),repeat)
                        if cache not in done:
                            done[cache]=count(y,order,v,again,stop,repeat)
                        totals[tol,label]+=done[cache]
                if model==DEFAULT:
                    # Eight charged trials in both GP8 and GP6_retest.
                    paid=count(y,order,v,again,np.full(len(starts),6),True)
                    for tol in TOLS:
                        totals[tol,'GP6_retest']+=paid
            sleep(.025)
        for (tol,label),a in totals.items():
            n,cost,seen,exact,near,gaps,tail=a
            assert n==trials*len(STARTS) and exact<=seen
            results.append(dict(frequency_kHz=freq,spot_um=spot,design_tol_pct=tol,
                family=label,sd_nm=sigma,replicates=trials,n=int(n),
                mean_total=cost/n,visited_pct=100*seen/n,exact_pct=100*exact/n,
                near_pct=100*near/n,mean_gap_pct=gaps/n,over_20_pct=100*tail/n))
    return results


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--smoke',action='store_true')
    test=parser.parse_args().smoke
    folds=read(OUT/'folds.csv')
    policies={(int(r['frequency_kHz']),int(r['spot_um']),int(r['tolerance_pct']),r['family']):r['rule'] for r in folds}
    clean={(int(r['frequency_kHz']),int(r['spot_um']),int(r['tolerance_pct']),r['family']):r for r in folds}
    y=load()
    clock=perf_counter()
    rows=[]
    for held,curve in enumerate(y):
        part=rows_for_panel(held,curve,policies,2 if test else 100)
        for r in part:
            if r['sd_nm']==0 and r['family'] in FROZEN:
                ref=clean[*CONDITIONS[held],r['design_tol_pct'],r['family']]
                for col in ('mean_total','exact_pct','near_pct'):
                    assert abs(r[col]-float(ref[col]))<1e-8
        rows+=part
        if not test:
            save('stress_partial.csv',rows)
        print(CONDITIONS[held],f"{perf_counter()-clock:.1f}s",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
        if test:
            return
    (OUT/'stress_partial.csv').replace(OUT/'stress.csv')
    grouped=defaultdict(list)
    for r in rows:
        grouped[r['design_tol_pct'],r['family'],r['sd_nm']].append(r)
    summary=[]
    for (tol,label,sigma),group in grouped.items():
        assert len(group)==6
        key='near_pct' if tol else 'exact_pct'
        stats={col:np.mean([r[col] for r in group]) for col in
               ['mean_total','visited_pct','exact_pct','near_pct','mean_gap_pct','over_20_pct']}
        summary.append(dict(design_tol_pct=tol,family=label,sd_nm=sigma,
            n=sum(r['n'] for r in group),**stats,worst_success_pct=min(r[key] for r in group)))
    save('stress_overview.csv',summary)


if __name__=="__main__":
    main()
