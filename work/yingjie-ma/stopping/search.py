"""Enumerate stop rules on shared prefixes, then perform condition holdout."""
from collections import defaultdict
from itertools import groupby
import resource
from time import perf_counter, sleep

import numpy as np
from model import CONDITIONS, DEFAULT, GP, N, OUT, P, SIMPLE, STARTS, load, save, simulate

TOLS = (0, 5)
BETA = np.arange(13) / 2
FLOORS = range(3,14)
A = len(STARTS)
C = len(CONDITIONS)
M = A*C
FAMILIES = ("simple_fixed", "simple_stop", "gp_fixed", "gp_stop",
            "default_fixed", "default_stop", "interpolated_stop", "suffix_only")
GRID_MODELS = SIMPLE + tuple(sorted(GP,key=lambda m:float(m.split('_')[1])))


def first_true(signals, floor=3):
    x=signals[:,floor-3:]
    return np.where(x.any(axis=1),floor+x.argmax(axis=1),14)


def flags(order,obs,margin,objective,kind,value):
    if kind=='bound':
        return margin[TOLS.index(objective)] >= value
    if kind=='suffix':
        # At each prefix j is the current best measured index, u the highest untested.
        n=len(obs)
        seen=np.zeros((n,N),bool)
        cols=[]
        rows=np.arange(n)
        for j in range(N-1):
            seen[rows,order[:,j]]=True
            if j>=2:
                best=np.where(obs[:,:j+1]==obs[:,:j+1].min(1,keepdims=True),order[:,:j+1],N).min(1)
                u=N-1-(~seen[:,::-1]).argmax(axis=1)
                cols.append(best-u>value)
        return np.column_stack(cols)
    if kind=='patience':
        running=np.minimum.accumulate(obs,axis=1)[:,2:-1]
        improved=np.diff(running,axis=1,prepend=np.inf)<0
        age=np.arange(11)-np.maximum.accumulate(np.where(improved,np.arange(11),0),axis=1)
        return age>=value
    raise ValueError(kind)


def apply_rule(key,objective,sim):
    _,kind,floor,value=key.split(':')
    if kind=='fixed':
        return np.full(len(sim[0]),int(floor),int)
    return first_true(flags(*sim,objective,kind,float(value)),int(floor))


def rule_grid(model,sim,tol):
    for budget in range(3,15):
        yield f"{model}:fixed:{budget}:0",np.full(len(sim[0]),budget,int)
    if model in SIMPLE:
        if model=='high':
            for k in range(1,12):
                sig=flags(*sim,tol,'suffix',k)
                yield f"{model}:suffix:3:{k}",first_true(sig)
        kind='patience'
        params=range(1,12)
    else:
        kind='bound'
        params=BETA
    for level in params:
        sig=flags(*sim,tol,kind,level)
        for floor in FLOORS:
            yield f"{model}:{kind}:{floor}:{level:g}",first_true(sig,floor)


def families(key):
    m,kind,floor,_=key.split(':')
    full=kind=='fixed' and floor=='14'
    if m in SIMPLE:
        if kind=='fixed':
            yield 'simple_fixed'
        if full or kind!='fixed':
            yield 'simple_stop'
        if kind=='suffix' or (full and m=='high'):
            yield 'suffix_only'
    elif m.startswith('linear'):
        if kind!='fixed' or full:
            yield 'interpolated_stop'
    else:
        if kind=='fixed':
            yield 'gp_fixed'
            if m==DEFAULT:
                yield 'default_fixed'
        if full or kind!='fixed':
            yield 'gp_stop'
            if m==DEFAULT:
                yield 'default_stop'


def select(metrics,ids,train):
    # Each candidate stores only (successes, total charged trials) per condition.
    cols=np.array(train)
    eligible=[]
    for key in ids:
        z=metrics[key][cols]
        low=int(min(z[:,0]))
        if low*10>=9*A:
            eligible.append((int(z[:,1].sum()), -low, -int(z[:,0].sum()), key))
    cost,negative_min,negative_total,key=min(eligible)
    return key,cost/(A*len(train)),-negative_min/A*100,-negative_total/(A*len(train))*100


def bank(model,all_y):
    starts=np.tile(STARTS,(C,1))
    t=simulate(model,starts,lambda r,q:all_y[r//A,q])
    assert np.array_equal(t[0][:,:3],starts) and (np.sort(t[0],axis=1)==np.arange(N)).all()
    return t


def summarize(key,sim,t,truth,tol,mask):
    order,obs,_=sim
    known=np.arange(N)<t[:,None]
    best=np.where(known,obs,np.inf).min(axis=1)
    rec=np.where(known & (obs==best[:,None]),order,N).min(axis=1)
    gap=100*(truth[np.arange(len(t)),rec]/truth.min(axis=1)-1)
    assert np.all((known & (order==rec[:,None])).any(1))
    g=gap[mask]
    budget=t[mask]
    return dict(rule=key,n=len(g),mean_total=budget.mean(),mean_extra=budget.mean()-3,
                full_sweep=int((budget==14).sum()),hits=int((g<=tol+1e-10).sum()),
                success_pct=100*np.mean(g<=tol+1e-10),exact_pct=100*np.mean(g<1e-10),
                near_pct=100*np.mean(g<=5+1e-10),mean_gap_pct=g.mean(),worst_gap_pct=g.max())


def groups(y,tol):
    observed=y[STARTS]
    target=y.min()*(1+tol/100)
    desc=(np.diff(observed,axis=1)<0).all(1)
    return dict(all=np.ones(A,bool),miss_acceptable=observed.min(1)>target,
                miss_exact=observed.min(1)>y.min(),descending=desc,
                left_desc_posthoc=desc & (STARTS[:,-1]<np.argmin(y)))


def paths(model):
    return OUT/f"cache/{model}.npz"


def save_bank(model,sim):
    path=paths(model)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.with_suffix('.tmp').open('wb') as f:
        np.savez_compressed(f,order=sim[0].astype('u1'),margin=sim[2])
    path.with_suffix('.tmp').replace(path)


def restore(model,y):
    with np.load(paths(model)) as f:
        order=f['order'].astype(int)
        return order,y[np.arange(M)[:,None]//A,order],f['margin']


def profile_select(y,metrics,families_by_name):
    rows=[]
    details=[]
    by_model=defaultdict(list)
    for tol in TOLS:
        scores=metrics[tol]
        for family in FAMILIES:
            pool=families_by_name[family]
            for held in range(C+1):
                train=[i for i in range(C) if i!=held]
                key,cost,worst,rate=select(scores,pool,train)
                if held==C:
                    rows.append(dict(tolerance_pct=tol,family=family,rule=key,
                                     fit_mean_total=cost,fit_worst_pct=worst,fit_rate_pct=rate))
                    continue
                by_model[key.split(':')[0]].append((held,tol,family,key,cost,worst,rate))
    save('descriptive_all_six.csv',rows)
    # Untuned controls are displayed separately. No fitting on the holdout.
    for tol in TOLS:
        for held in range(C):
            for name,key in [('GP8',DEFAULT+':fixed:8:0'),('GPbeta2',DEFAULT+':bound:3:2'),
                             ('linear_beta2','linear_2_2:bound:3:2'),
                             ('high8','high:fixed:8:0'),('full','high:fixed:14:0')]+[
                             (f'suffix{k}',f'high:suffix:3:{k}') for k in range(1,12)]:
                by_model[key.split(':')[0]].append((held,tol,name,key,'','',''))
    groups_out=[]
    for model,items in by_model.items():
        sim=restore(model,y)
        for held,tol,family,key,cost,worst,rate in items:
            block=slice(held*A,(held+1)*A)
            chunk=tuple([arr[block] for arr in sim[:2]]+[sim[2][:,block]])
            t=apply_rule(key,tol,chunk)
            frequency,spot=CONDITIONS[held]
            base=dict(tolerance_pct=tol,family=family,frequency_kHz=frequency,spot_um=spot,
                      training_mean=cost,training_worst_pct=worst,training_pct=rate)
            for name,mask in groups(y[held],tol).items():
                if not mask.any():
                    continue
                summary=summarize(key,chunk,t,np.broadcast_to(y[held],(A,N)),tol,mask)
                if name=='all':
                    assert tuple(metrics[tol][key][held])==(summary['hits'],t.sum())
                    details.append(dict(**base,**summary))
                groups_out.append(dict(**base,subset=name,**summary))
    details.sort(key=lambda r:(r['tolerance_pct'],r['family'],r['frequency_kHz'],r['spot_um']))
    save('folds.csv',details)
    save('subgroups.csv',groups_out)
    results=[]
    for (tol,family),group in groupby(details,lambda r:(r['tolerance_pct'],r['family'])):
        block=list(group)
        assert len(block)==6
        hits=sum(r['hits'] for r in block)
        results.append(dict(tolerance_pct=tol,family=family,n=M,
            mean_total=sum(r['mean_total'] for r in block)/C,
            hits=hits,success_pct=100*hits/M,
            worst_pct=min(r['success_pct'] for r in block),
            passed=sum(r['hits']*10>=9*A for r in block),
            mean_gap_pct=np.mean([r['mean_gap_pct'] for r in block]),
            worst_gap_pct=max(r['worst_gap_pct'] for r in block)))
    save('overview.csv',results)
    return results


def main():
    clock=perf_counter()
    y=load()
    metrics={t:{} for t in TOLS}
    fam=defaultdict(list)
    table=[]
    for count,model in enumerate(GRID_MODELS,1):
        sim=bank(model,y)
        save_bank(model,sim)
        # All full paths are independent of the benchmark minimum.
        best=np.minimum.accumulate(sim[1],axis=1)
        target=np.repeat(y.min(1),A)
        for tol in TOLS:
            for key,t in rule_grid(model,sim,tol):
                if tol==0:
                    for group in families(key):
                        fam[group].append(key)
                success=best[np.arange(M),t-1]<=target*(1+tol/100)
                scores=np.column_stack((success.reshape(C,A).sum(1),t.reshape(C,A).sum(1)))
                metrics[tol][key]=scores
                table.append(dict(tolerance_pct=tol,rule=key,**{
                    f"{what}_{freq}_{spot}":int(scores[j,k]) for k,what in enumerate(['hits','trials'])
                    for j,(freq,spot) in enumerate(CONDITIONS)}))
        if count%5==0 or count==len(GRID_MODELS):
            print(f"{count}/{len(GRID_MODELS)} searches, {len(table)} scored rules, {perf_counter()-clock:.1f}s",flush=True)
            sleep(.08)
    save('grid.csv',table)
    results=profile_select(y,metrics,fam)
    for r in results:
        if r['family'] in FAMILIES:
            print(r['tolerance_pct'],r['family'],*[round(r[k],3) for k in ('mean_total','success_pct','worst_pct','passed')])
    print('Model-start replays:',len(GRID_MODELS)*M,'rule-start checks:',len(table)*M,
          'elapsed',round(perf_counter()-clock,2),'maxrss',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__=="__main__":
    main()
