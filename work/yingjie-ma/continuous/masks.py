"""Enumerate all endpoint-preserving eight-power masks. One real check per policy."""
from itertools import combinations
from time import perf_counter, sleep

import numpy as np

from pipeline import (N, P, CONDITIONS, OUT, MASKS, load, certified, full_key,
                      save, search)
from model import DEFAULT, forecast

AVAILABLE = np.array([(0,*interior,13) for interior in combinations(range(1,13),6)])
TRIPLES = np.array(list(combinations(range(8),3)))
SIZE = len(TRIPLES)
POOL = len(AVAILABLE)*SIZE
BITS = 1<<np.arange(N)
HIDDEN = np.ones((len(AVAILABLE),N),bool)
HIDDEN[np.arange(len(AVAILABLE))[:,None],AVAILABLE]=False
MIDPOINTS = np.array([i for i,row in enumerate(AVAILABLE) if tuple(row) in MASKS.values()])
assert len(AVAILABLE)==924 and SIZE==56 and len(MIDPOINTS)==2


def replay(y):
    starts=AVAILABLE[:,TRIPLES].reshape(-1,3)
    subset=np.arange(POOL)//SIZE
    known=BITS[starts].sum(axis=1)
    # Each reachable state is the mask of measured powers. Hyperparameters are fixed.
    mu=np.empty((1<<N,N))
    lcb=np.empty_like(mu)
    incumbent=np.empty(1<<N,int)
    seen_scores=np.full_like(mu,np.nan)
    active=np.arange(POOL)
    for t in range(3,9):
        if not len(active):
            break
        masks=np.unique(known[active])
        for offset in range(0,len(masks),512):
            part=masks[offset:offset+512]
            row,j=np.where((part[:,None]&BITS)!=0)
            seen_scores[part[row],j]=y[j]
            values=seen_scores[part]
            incumbent[part]=np.nanargmin(values,axis=1)
            _,u,std=forecast(DEFAULT,values)
            mu[part]=u
            lcb[part]=u-2*std
        if t==8:
            break
        ids=known[active]
        allowed=~HIDDEN[subset[active]] & ((ids[:,None]&BITS)==0)
        lower=np.where(allowed,lcb[ids],np.inf)
        best_lower=lower.min(1)
        sd=np.maximum(np.nanstd(seen_scores[ids],axis=1),1e-8)
        j=(lower<=best_lower[:,None]+1e-12*sd[:,None]).argmax(1)
        keep=best_lower < seen_scores[ids,incumbent[ids]]
        active=active[keep]
        known[active]|=BITS[j[keep]]
    assert not (((known[:,None]&BITS)!=0)&HIDDEN[subset]).any()
    return known,incumbent,mu,lcb


def decisions(panel,data):
    known,best_by_state,mu,lcb=replay(data[panel])
    groups=np.arange(POOL)//SIZE
    forbidden=HIDDEN[groups]
    unique=np.unique(known)
    keys={state:full_key(panel,tuple(np.flatnonzero(state&BITS))) for state in unique}
    curves=certified(keys.values(),data)
    refined=np.zeros(1<<N)
    refined[unique]=[curves[keys[s]]['candidate_W'] for s in unique]
    x=refined[known]
    best=best_by_state[known]
    dist=np.where(forbidden,np.abs(P-x[:,None]).round(10),np.inf)
    adjacent=np.where(forbidden,abs(np.arange(N)-best[:,None]),N+1)
    arms={'continuous':dist.argmin(1),'neighbor_low':adjacent.argmin(1),
          'neighbor_high':N-1-adjacent[:,::-1].argmin(1),
          'grid_mean':np.where(forbidden,mu[known],np.inf).argmin(1),
          'grid_lcb':np.where(forbidden,lcb[known],np.inf).argmin(1)}
    for q in arms.values():
        assert forbidden[np.arange(POOL),q].all()
    durations=np.sum((known[:,None]&BITS)!=0,axis=1)
    assert durations.min()>=3 and durations.max()<=8
    return groups,known,best,x,arms,durations,mu[known,arms['continuous']]


def main():
    start=perf_counter()
    data=load()
    metric=[]

    for c,(f,d) in enumerate(CONDITIONS):
        group,known,best,x,arms,cost,guess=decisions(c,data)
        y=data[c]
        # Start scoring only after freezing locations and arms.
        target=y.argmin()
        distance=abs(x-P[arms['continuous']])
        was=best==target
        alt=np.isin(group,MIDPOINTS)
        hold=HIDDEN[group,target]
        assert not (was & hold).any()
        gainable=y[best]>np.where(HIDDEN[group],y,np.inf).min(1)
        pred_err=guess-y[arms['continuous']]
        np.savez_compressed(OUT/f'masks_{f}_{d}.npz',mask_index=group.astype('u2'),
                starts=AVAILABLE[:,TRIPLES].reshape(-1,3).astype('u1'),
                observed_mask=known.astype('u2'),candidate_W=x,best=best.astype('u1'),
                prediction_nm=guess,**{k:a.astype('u1') for k,a in arms.items()})
        cuts={'all':np.ones(len(x),bool),'reserved_best':hold,'miss':~was,
              'offset_le_0.1_W':distance<=.1,'alternating':alt}
        for name,indices in cuts.items():
            for label,q in arms.items():
                val=np.minimum(y[best],y[q])
                n=indices.sum()
                metric.append(dict(frequency_kHz=f,spot_um=d,subset=name,method=label,n=n,
                  total_trials=int(cost[indices].sum()+n),already=int(was[indices].sum()),
                  possible_improvements=int(gainable[indices].sum()),
                  improved=int((val[indices]<y[best[indices]]).sum()),
                  exact=int((val[indices]==min(y)).sum()),
                  near=int((val[indices]<=min(y)*1.05).sum()),
                  gain_nm=(y[best[indices]]-val[indices]).sum(),
                  offset_W=distance[indices].sum(),abs_pred_error_nm=abs(pred_err[indices]).sum()))
        # Scalar independent prefix check. Every random path reads only the eight available labels.
        rng=np.random.default_rng(909+c)
        for i in rng.choice(POOL,160,replace=False):
            a=tuple(AVAILABLE[group[i]])
            z=tuple(AVAILABLE[group[i],TRIPLES[i%SIZE]])
            masked=np.full(N,-999.)
            masked[list(a)]=y[list(a)]
            hist,t,_=search(z,a,masked.__getitem__)
            assert t==cost[i] and BITS[list(hist)].sum()==known[i]
        print(f,d,len(np.unique(known)),'different measured sets',round(perf_counter()-start,2),'s',flush=True)
        sleep(.08)
    save('mask_totals',metric)
    rows=[]
    for name in cuts:
        for method in arms:
            s=[r for r in metric if r['subset']==name and r['method']==method]
            n=sum(r['n'] for r in s)
            def total(k):
                return sum(r[k] for r in s)
            rows.append(dict(subset=name,method=method,n=n,mean_total=total('total_trials')/n,
                before=total('already'),exact=total('exact'),exact_pct=100*total('exact')/n,
                near_pct=100*total('near')/n,possible_improvements=total('possible_improvements'),
                improved=total('improved'),mean_gain_nm=total('gain_nm')/n,
                mean_offset_W=total('offset_W')/n if method=='continuous' else '',
                check_mae_nm=total('abs_pred_error_nm')/n if method=='continuous' else ''))
    save('mask_summary',rows)


if __name__=='__main__':
    main()
