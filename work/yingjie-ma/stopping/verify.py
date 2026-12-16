"""Integrity tests for the stopping experiment. Run after all batches."""
from time import sleep
from collections import defaultdict
import numpy as np
from model import OUT, DEFAULT, SIMPLE, P, CONDITIONS, STARTS, read, load, simulate, save
from search import A, C, M, TOLS, GRID_MODELS, apply_rule, restore, families, FAMILIES, select
from stress import GUARD
from retest import choose

def perturb(y):
    rng=np.random.default_rng(608)
    starts=np.tile(STARTS,(C,1))
    grid=np.arange(14)
    for num,model in enumerate(GRID_MODELS,1):
        order,obs,margin=restore(model,y)
        t=rng.integers(3,14,M)
        corrupted=rng.uniform(500,1000,(M,14))
        prefix=grid<t[:,None]
        r,j=np.where(prefix)
        corrupted[r,order[r,j]]=obs[r,j]
        def query(i,q):
            return corrupted[i,q]
        alt,_,signals=simulate(model,starts,query)
        mask=grid<=t[:,None]
        assert np.array_equal(alt[mask],order[mask])
        if model not in SIMPLE:
            u=np.arange(3,14)<=t[:,None]
            assert np.allclose(margin[:,u],signals[:,u])
        if num%5==0:
            sleep(.06)
    # Positive control: varying a visible score must change some decision.
    starts=np.array([[1,2,3]])
    def fourth(x):
        return simulate(DEFAULT,starts,lambda r,q:x[q],4)[0][0,-1]
    orig=y[0].copy()
    q=fourth(orig)
    assert any(fourth(np.where(grid==3,v,orig))!=q for v in (1,90,300))
    return f'{M*len(GRID_MODELS):,} hidden-suffix perturbations and visible-score control'


def fold_checks():
    scores={t:{} for t in TOLS}
    by=defaultdict(list)
    grid=read(OUT/'grid.csv')
    for row in grid:
        tol=int(row['tolerance_pct'])
        key=row['rule']
        scores[tol][key]=np.array([[int(row[f'{s}_{f}_{d}']) for s in ('hits','trials')]
                                   for f,d in CONDITIONS])
        if tol==0:
            for group in families(key):
                by[group].append(key)
    count=0
    for row in read(OUT/'folds.csv'):
        family=row['family']
        if family not in FAMILIES:
            continue
        count+=1
        held=CONDITIONS.index((int(row['frequency_kHz']),int(row['spot_um'])))
        train=[i for i in range(C) if i!=held]
        block=scores[int(row['tolerance_pct'])]
        pool=by[family]
        changed={}
        for key in pool:
            z=block[key].copy()
            z[held]=[0,100000] if key==row['rule'] else [364,0]
            changed[key]=z
        assert select(changed,pool,train)[0]==row['rule']
        assert int(row['hits'])==block[row['rule']][held,0]
    assert count==C*len(FAMILIES)*2
    return f'{count} training decisions invariant to replacing the entire held-out score column'


def direct(y,start,min_total,k=2):
    # Independent online implementation. No lookup ahead of a real query.
    visible={int(i):y[i] for i in start}
    steps=[]
    while True:
        current=min(visible,key=lambda j:(visible[j],j))
        unseen=set(range(14))-set(visible)
        ready=current>=k and all(j in visible for j in range(current-k,14))
        done=not unseen or (ready and len(visible)>=min_total)
        steps.append(dict(total=len(visible),best_W=P[current],best_nm=y[current],
                          highest_unseen_W=P[max(unseen)] if unseen else '',
                          next_W='' if done else P[max(unseen)],stop=int(done)))
        if done:
            return current,steps,list(visible)
        j=max(unseen)
        visible[j]=y[j]


def trace(y):
    order,obs,margin=restore('high',y)
    sim=(order,obs,margin)
    trajectory=[]
    checks=[]
    for name,floor,k in [('suffix1',3,1),('suffix2',3,2),('suffix3',3,3),('guard',4,2)]:
        rule=f'high:suffix:{floor}:{k}'
        t=apply_rule(rule,0,sim)
        for i,total in enumerate(t):
            p,s=divmod(i,A)
            v=y[p]
            j,steps,ids=direct(v,STARTS[s],floor,k)
            assert total==len(ids) and np.array_equal(ids,order[i,:total])
            assert j==ids[np.argmin(obs[i,:total])]
            f,d=CONDITIONS[p]
            checks.append(dict(method=name,frequency_kHz=f,spot_um=d,
                start_W=' '.join(f'{w:.3f}' for w in P[STARTS[s]]),
                total=total,additional=total-3,selected_W=P[j],selected_nm=v[j],
                exact=int(j==v.argmin()),gap_pct=100*(v[j]/v.min()-1)))
            if p==0 and tuple(STARTS[s]) in [(1,2,3),(11,12,13)]:
                for step in steps:
                    trajectory.append(dict(method=name,start_W=checks[-1]['start_W'],**step))
    for group in ('suffix1','suffix2','suffix3','guard'):
        sub=[r for r in checks if r['method']==group]
        stress=[r for r in read(OUT/'stress_overview.csv')
                if int(r['design_tol_pct'])==0 and float(r['sd_nm'])==0
                and r['family']==('guard_after_review' if group=='guard' else group)][0]
        assert abs(np.mean([r['total'] for r in sub])-float(stress['mean_total']))<1e-8
        assert abs(100*np.mean([r['exact'] for r in sub])-float(stress['exact_pct']))<1e-8
    save('direct_checks.csv',checks)
    save('example_steps.csv',trajectory)
    # Construct a second compatible response table, never used for training.
    v=y[0].copy()
    j,_,ids=direct(v,[11,12,13],4)
    assert 0 not in ids and P[j]==21.97
    v[0]=v[j]/2
    j2,_,ids2=direct(v,[11,12,13],4)
    assert ids==ids2 and j==j2 and v.argmin()!=j2
    return f'{len(checks):,} online stopping paths matched. Counterexample reproduced on separate synthetic table'


def noise_checks():
    for name in ['retest','confirm','shortlist']:
        grid=read(OUT/f'{name}_grid.csv')
        panels=defaultdict(lambda:defaultdict(dict))
        for r in grid:
            p=CONDITIONS.index((int(r['frequency_kHz']),int(r['spot_um'])))
            panels[float(r.get('sd_nm',2))][p][r['plan']]=[int(r[c]) for c in ('trials','hits','near','retested','n')]
        for r in read(OUT/f'{name}_folds.csv'):
            threshold=int(r['training_threshold'])
            if not threshold:
                continue
            p=CONDITIONS.index((int(r['frequency_kHz']),int(r['spot_um'])))
            scores=panels[float(r['sd_nm'])]
            group=r.get('k','any')
            names=[s for s in scores[0] if group=='any' or s.startswith('top'+group+'_')]
            matrix=np.array([[scores[i][s] for s in names] for i in range(C) if i!=p])
            j,ok,worst=choose(matrix,threshold,names)
            assert r['plan']==names[j] and int(ok)==int(r['feasible'])
            assert abs(float(r['train_worst_pct'])-worst)<1e-10
            assert float(r['exact_pct'])<=float(r['near_pct'])+1e-9
            if name!='retest':
                assert float(r['exact_pct'])<=float(r.get('top2_pct',r.get('shortlist_pct')))+1e-9
    stress=read(OUT/'stress.csv')
    for row in stress:
        assert float(row['visited_pct'])+1e-9>=float(row['exact_pct'])
        if row['family'] in ['GP6_retest','GP8']:
            assert float(row['mean_total'])==8
    return 'Noise fold assignments, infeasible fallbacks, shortlist ceilings and equal 8-trial costs checked'


def main():
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    y=load()
    for row in read(OUT/'measurement_summary.csv'):
        i=CONDITIONS.index((int(row['frequency_kHz']),int(row['spot_um'])))
        assert abs(y[i].min()-float(row['best_nm']))<1e-8
    assert [int((y[i][STARTS].min(1)>y[i].min()*1.05).sum()) for i in range(6)]==[220,286,220,286,286,220]
    messages=[perturb(y),fold_checks(),trace(y),noise_checks()]
    print(*messages,sep='\n')
    (OUT/'checks.txt').write_text(''.join(f'PASS  {m}\n' for m in messages),encoding='utf-8')


if __name__=='__main__':
    main()
