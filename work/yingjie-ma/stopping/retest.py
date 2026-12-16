"""Extra sensitivity analysis after the first stress test. No policy sees the true gap."""
import numpy as np
from time import perf_counter, sleep
from model import CONDITIONS, STARTS, N, load, save, simulate
from search import apply_rule
from stress import GUARD

SD = (.5,1,2)
K = (2,3,4)
R = (1,2,3,4,5,6,8,10,15,20,24,32,48)
H = (.5,1,1.5,2,2.5,3,4,np.inf)
REPS = 100
NAMES = ['none'] + [f'top{k}_r{r}_h{h:g}' for r in R for k in K for h in H]


def totals(y,sd,panel,stream,reps=REPS):
    # Every replicate has its own noise per start. K and r share random prefixes.
    rng=np.random.default_rng([221608,stream,panel])
    counters=np.zeros((len(NAMES),5),dtype=np.int64)
    for batch in range(0,reps,10):
        x=np.tile(STARTS,(min(10,reps-batch),1))
        n=len(x)
        noisy=y+sd*rng.standard_normal((n,N))
        sim=simulate("high",x,lambda r,q:noisy[r,q])
        t=apply_rule(GUARD,0,sim)
        order,obs,_=sim
        available=np.where(np.arange(N)<t[:,None],obs,np.inf)
        ranks=np.lexsort((order,available),axis=1)[:,:max(K)]
        top=np.take_along_axis(order,ranks,axis=1)
        scores=np.take_along_axis(available,ranks,axis=1)
        assert np.isfinite(scores).all()
        gate=(scores[:,1]-scores[:,0])[:,None] <= sd*np.array(H)
        n_gate=gate.sum(axis=0)
        best=top[:,0]
        target=np.argmin(y)
        good=y<=1.05*y.min()
        counters[0]+=np.array([t.sum(),(best==target).sum(),good[best].sum(),0,n])
        # The simulator provides independent readings only for selected settings.
        # Gaussian sums over the next r-prev draws avoid a large repeat tensor.
        acc=scores.copy()
        prev=0
        cursor=1
        for r in R:
            delta=r-prev
            acc+=delta*y[top]+np.sqrt(delta)*sd*rng.standard_normal(top.shape)
            prev=r
            for k in K:
                winner=np.where(acc[:,:k]==acc[:,:k].min(1,keepdims=True),top[:,:k],N).min(1)
                rec=np.where(gate,winner[:,None],best[:,None])
                a=counters[cursor:cursor+len(H)]
                a[:,0]+=t.sum()+k*r*n_gate
                a[:,1]+=(rec==target).sum(axis=0)
                a[:,2]+=good[rec].sum(axis=0)
                a[:,3]+=n_gate
                a[:,4]+=n
                cursor+=len(H)
        assert cursor==len(NAMES)
        sleep(.012)
    return counters


def choose(table,threshold,names=NAMES):
    # table shape = five training conditions x all rules x metrics.
    trial_sum=table[:,:,0].sum(0)
    counts=table[:,:,1]
    worst=counts.min(0)
    total=counts.sum(0)
    n=table[0,0,-1]
    ok=np.flatnonzero(worst*100>=n*threshold)
    if len(ok):
        j=min(ok,key=lambda j:(trial_sum[j],-worst[j],-total[j],names[j]))
    else:
        j=min(range(len(names)),key=lambda j:(-worst[j],trial_sum[j],-total[j],names[j]))
    return j,bool(len(ok)),100*worst[j]/n


def main():
    y=load()
    rows,overall,grid=[],[],[]
    start=perf_counter()
    for sd in SD:
        train=np.array([totals(curve,sd,c,0) for c,curve in enumerate(y)])
        rules={(c,threshold):choose(np.delete(train,c,axis=0),threshold)
               for c in range(6) for threshold in (90,95)}
        valid=np.array([totals(curve,sd,c,1) for c,curve in enumerate(y)])
        for held,(freq,spot) in enumerate(CONDITIONS):
            for j,name in enumerate(NAMES):
                cost,hits,near,paid,n=train[held,j]
                grid.append(dict(sd_nm=sd,frequency_kHz=freq,spot_um=spot,plan=name,
                                 trials=cost,hits=hits,near=near,retested=paid,n=n))
            for threshold in (0,90,95):
                j,feasible,train_worst=rules.get((held,threshold),(0,True,''))
                cost,hits,near,paid,n=valid[held,j]
                rows.append(dict(sd_nm=sd,training_threshold=threshold,frequency_kHz=freq,
                    spot_um=spot,plan=NAMES[j],feasible=int(feasible),train_worst_pct=train_worst,
                    n=n,mean_total=cost/n,exact_pct=100*hits/n,near_pct=100*near/n,
                    retested_pct=100*paid/n))
        for threshold in (0,90,95):
            sub=[r for r in rows if r['sd_nm']==sd and r['training_threshold']==threshold]
            overall.append(dict(sd_nm=sd,training_threshold=threshold,n=sum(r['n'] for r in sub),
                mean_total=np.mean([r['mean_total'] for r in sub]),exact_pct=np.mean([r['exact_pct'] for r in sub]),
                near_pct=np.mean([r['near_pct'] for r in sub]),worst_pct=min(r['exact_pct'] for r in sub),
                passed=sum(r['exact_pct']>=90 for r in sub),feasible_folds=sum(r['feasible'] for r in sub)))
        print(sd,'nm',round(perf_counter()-start,2),'s',flush=True)
        save('retest_grid.csv',grid)
        save('retest_folds.csv',rows)
        save('retest_overview.csv',overall)


if __name__=="__main__":
    main()
