"""An exploratory countercheck on a two-candidate ceiling under strong noise."""
from time import perf_counter,sleep
import numpy as np
from model import CONDITIONS, STARTS, N, save, load, simulate
from search import apply_rule
from retest import choose, REPS
from stress import GUARD

SIGMA=2
LEVELS=(1,1.5,1.75,2,2.25,2.5,3)
CAPS=(4,8,16,24,32,48,64,96)
SIZES=(2,3,4)
NAMES=[f'top{k}_c{c:g}_cap{cap}' for k in SIZES for c in LEVELS for cap in CAPS]


def totals(y,condition,stream):
    rng=np.random.default_rng([150608,stream,condition])
    totals=np.zeros((len(NAMES),6),int)
    for b in range(0,REPS,5):
        x=np.tile(STARTS,(min(5,REPS-b),1))
        n=len(x)
        obs=y+SIGMA*rng.standard_normal((n,N))
        sim=simulate('high',x,lambda r,q:obs[r,q])
        t=apply_rule(GUARD,0,sim)
        path=sim[0]
        v=np.where(np.arange(N)<t[:,None],sim[1],np.inf)
        idx=np.lexsort((path,v),axis=1)[:,:4]
        top=np.take_along_axis(path,idx,axis=1)
        # Column 0 is the charged screen. Every further column costs K trials.
        sums=y[top][:,:,None]+SIGMA*rng.standard_normal((n,4,max(CAPS)))
        sums[:,:,0]=np.take_along_axis(v,idx,axis=1)
        np.cumsum(sums,axis=2,out=sums)
        j=0
        best=sums[:,0].copy()
        second=np.full_like(best,np.inf)
        for k in SIZES:
            candidate=sums[:,k-1]
            second=np.minimum(second,np.maximum(best,candidate))
            best=np.minimum(best,candidate)
            in_set=(top[:,:k]==y.argmin()).any(1).sum()
            z=(second-best)/(SIGMA*np.sqrt(2*np.arange(1,max(CAPS)+1)))
            for c in LEVELS:
                ok=z>=c
                ok[:,-1]=True
                stop=ok.argmax(1)
                for cap in CAPS:
                    r=np.minimum(stop,cap-1)
                    final=sums[np.arange(n),:k,r]
                    rec=np.where(final==final.min(1,keepdims=True),top[:,:k],N).min(1)
                    totals[j]+=np.array([t.sum()+k*r.sum(),(rec==y.argmin()).sum(),
                        (y[rec]<=1.05*y.min()).sum(),(r>0).sum(),n,in_set])
                    j+=1
        sleep(.012)
    assert (totals[:,1]<=totals[:,5]).all()
    return totals


def main():
    clock=perf_counter()
    y=load()
    train=np.array([totals(curve,p,0) for p,curve in enumerate(y)])
    frozen={}
    for group in (2,3,4,'any'):
        ids=np.array([i for i,plan in enumerate(NAMES) if group=='any' or plan.startswith(f'top{group}_')])
        for p in range(6):
            for threshold in (90,95):
                j,ok,worst=choose(np.delete(train[:,ids,:5],p,axis=0),threshold,[NAMES[i] for i in ids])
                frozen[group,p,threshold]=(ids[j],ok,worst)
    print('Shortlist training complete',round(perf_counter()-clock,1),flush=True)
    test=np.array([totals(curve,p,1) for p,curve in enumerate(y)])
    rows,summary,grid=[],[],[]
    for p,(f,d) in enumerate(CONDITIONS):
        for j,name in enumerate(NAMES):
            cost,hits,near,paid,n,inside=train[p,j]
            grid.append(dict(frequency_kHz=f,spot_um=d,plan=name,trials=cost,
                        hits=hits,near=near,retested=paid,n=n,inside=inside))
    for group in (2,3,4,'any'):
        for threshold in (90,95):
            block=[]
            for p,(freq,spot) in enumerate(CONDITIONS):
                j,ok,worst=frozen[group,p,threshold]
                cost,hits,near,paid,n,inside=test[p,j]
                block.append(dict(sd_nm=SIGMA,k=group,training_threshold=threshold,
                     frequency_kHz=freq,spot_um=spot,plan=NAMES[j],feasible=int(ok),
                     train_worst_pct=worst,n=n,mean_total=cost/n,exact_pct=100*hits/n,
                     near_pct=100*near/n,retested_pct=100*paid/n,shortlist_pct=100*inside/n))
            rows+=block
            summary.append(dict(sd_nm=SIGMA,k=group,training_threshold=threshold,
                 n=sum(r['n'] for r in block),mean_total=np.mean([r['mean_total'] for r in block]),
                 exact_pct=np.mean([r['exact_pct'] for r in block]),
                 worst_pct=min(r['exact_pct'] for r in block),
                 worst_shortlist_pct=min(r['shortlist_pct'] for r in block),
                 passed=sum(r['exact_pct']>=90 for r in block),feasible_folds=sum(r['feasible'] for r in block)))
    save('shortlist_grid.csv',grid)
    save('shortlist_folds.csv',rows)
    save('shortlist_overview.csv',summary)
    print('Shortlist test complete',round(perf_counter()-clock,1),flush=True)


if __name__=='__main__':
    main()
