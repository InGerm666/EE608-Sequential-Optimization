"""Sequential top-two confirmation after the exploratory high-first screen."""
from time import perf_counter,sleep
import numpy as np
from model import CONDITIONS, STARTS, N, load, save, simulate
from retest import SD, REPS, choose
from stress import GUARD
from search import apply_rule

LEVELS=np.arange(.5,3.01,.25)
CAPS=(2,3,4,6,8,12,16,24,32,48,64,96)
PLANS=['none']+[f'c{c:g}_cap{cap}' for c in LEVELS for cap in CAPS]


def counts(y,sigma,p,stream,reps=REPS):
    rng=np.random.default_rng([414608,stream,p])
    score=np.zeros((len(PLANS),6),int)
    for b in range(0,reps,10):
        starts=np.tile(STARTS,(min(10,reps-b),1))
        n=len(starts)
        rows=np.arange(n)
        obs=y+sigma*rng.standard_normal((n,N))
        sim=simulate('high',starts,lambda r,q:obs[r,q])
        t=apply_rule(GUARD,0,sim)
        available=np.where(np.arange(N)<t[:,None],sim[1],np.inf)
        ranked=np.lexsort((sim[0],available),axis=1)
        pair=np.take_along_axis(sim[0],ranked[:,:2],axis=1)
        left,right=pair.T
        target=y.argmin()
        top2=(pair==target).any(1).sum()
        # Generate differences for independent paired reads. Column zero uses
        # the screen readings. A pair costs two, even though only the gap is stored.
        sums=(y[right]-y[left])[:,None]+np.sqrt(2)*sigma*rng.standard_normal((n,max(CAPS)))
        sums[:,0]=obs[rows,right]-obs[rows,left]
        np.cumsum(sums,axis=1,out=sums)
        evidence=np.abs(sums)/(sigma*np.sqrt(2*np.arange(1,max(CAPS)+1)))
        def evaluate(j,r):
            gap=sums[rows,r]
            choice=np.where((gap>0) | ((gap==0) & (left<right)),left,right)
            score[j]+=np.array([t.sum()+2*r.sum(),(choice==target).sum(),
                (y[choice]<=1.05*y.min()).sum(),(r>0).sum(),n,top2])
        evaluate(0,np.zeros(n,int))
        j=1
        for c in LEVELS:
            signal=evidence>=c
            signal[:,-1]=True
            stop=signal.argmax(axis=1)
            for cap in CAPS:
                evaluate(j,np.minimum(stop,cap-1))
                j+=1
        sleep(.012)
    assert (score[:,1]<=score[:,5]).all()
    return score


def main():
    clock=perf_counter()
    y=load()
    rows,summary,grid=[],[],[]
    for sigma in SD:
        train=np.array([counts(curve,sigma,p,0) for p,curve in enumerate(y)])
        frozen={(p,threshold):choose(np.delete(train[:,:,:5],p,axis=0),threshold,PLANS)
                for p in range(6) for threshold in (90,95)}
        test=np.array([counts(curve,sigma,p,1) for p,curve in enumerate(y)])
        for p,(f,d) in enumerate(CONDITIONS):
            for i,name in enumerate(PLANS):
                cost,hits,near,paid,n,pair=train[p,i]
                grid.append(dict(sd_nm=sigma,frequency_kHz=f,spot_um=d,plan=name,trials=cost,
                                 hits=hits,near=near,retested=paid,n=n,top2=pair))
            for threshold in (0,90,95):
                j,ok,worst=frozen.get((p,threshold),(0,True,''))
                cost,hits,near,paid,n,pair=test[p,j]
                rows.append(dict(sd_nm=sigma,training_threshold=threshold,frequency_kHz=f,
                    spot_um=d,plan=PLANS[j],feasible=int(ok),train_worst_pct=worst,
                    n=n,mean_total=cost/n,exact_pct=100*hits/n,near_pct=100*near/n,
                    retested_pct=100*paid/n,top2_pct=100*pair/n))
        for threshold in (0,90,95):
            block=[r for r in rows if r['sd_nm']==sigma and r['training_threshold']==threshold]
            stats={k:np.mean([r[k] for r in block]) for k in ('mean_total','exact_pct','near_pct','top2_pct')}
            summary.append(dict(sd_nm=sigma,training_threshold=threshold,n=sum(r['n'] for r in block),
                **stats,worst_pct=min(r['exact_pct'] for r in block),passed=sum(r['exact_pct']>=90 for r in block),
                feasible_folds=sum(r['feasible'] for r in block)))
        save('confirm_grid.csv',grid)
        save('confirm_folds.csv',rows)
        save('confirm_overview.csv',summary)
        print(sigma,'nm',round(perf_counter()-clock,2),'s',flush=True)


if __name__=='__main__':
    main()
