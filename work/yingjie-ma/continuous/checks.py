"""Validate the two stages, the reserved labels and the continuous optimization bound."""
import numpy as np
from pipeline import CONDITIONS, P, FULL, OUT, LENGTH, CLASSIC, fit, load, search, save, predict
from model import read, DEFAULT, STARTS, simulate
from masks import AVAILABLE, BITS, HIDDEN, POOL, MIDPOINTS, SIZE
from identifiability import smooth, EXTRA_POWER, EXTRA_SCORE


def full_checks(data):
    cases=read(OUT/'frozen_recommendations.csv')
    assert len(cases)==len(STARTS)*6
    total=0
    for c,y in enumerate(data):
        # Independent batched implementation from the earlier experiment.
        paths,_,margins=simulate(DEFAULT,STARTS,lambda rows,q:y[q])
        signals=margins[0]>=2
        stop=np.where(signals.any(1),3+signals.argmax(1),14)
        for a,initial in enumerate(STARTS):
            row=cases[c*len(STARTS)+a]
            t=int(row['stop'])
            assert t==stop[a]
            prefix=paths[a,:t]
            assert np.allclose(P[prefix],list(map(float,row['observed_W'].split())))
            seen={i:y[i] for i in prefix}
            def guarded(i):
                assert i in seen
                return seen[i]
            replay,count,_=search(tuple(initial),FULL,guarded)
            assert count==t and tuple(prefix)==replay
            gp=fit(seen)
            x=float(row['candidate_W'])
            mu,_=predict(gp,np.array([x]))
            assert abs(mu[0]-float(row['predicted_nm']))<1e-8
            assert float(row['objective_bound_nm'])<.0001
            total+=1
    return f'{total} online histories reproduced with no access to a later score. All stop times agree with the independent GP implementation.'


def check_masks(data):
    decisions=0
    results=[]
    for c,y in enumerate(data):
        f,d=CONDITIONS[c]
        with np.load(OUT/f'masks_{f}_{d}.npz') as files:
            mask=files['mask_index'].astype(int)
            seen=files['observed_mask'][:,None] & BITS != 0
            unavailable=HIDDEN[mask]
            n=seen.sum(1)
            assert not (seen & unavailable).any()
            assert np.all(np.bincount(mask)==SIZE)
            start=files['starts']
            ix=np.arange(POOL)
            assert (seen[ix[:,None],start]).all()
            inc=np.where(seen,y,np.inf).argmin(1)
            assert np.array_equal(files['best'],inc)
            x=files['candidate_W']
            for arm in ('continuous','neighbor_low','neighbor_high','grid_mean','grid_lcb'):
                assert unavailable[ix,files[arm]].all()
            def check_location(anchor):
                distance=np.abs(P-anchor[:,None]).round(10)
                dist=np.where(unavailable,distance,np.inf)
                first=dist.argmin(1)
                left=np.where(unavailable & (P<anchor[:,None]),distance,np.inf)
                right=np.where(unavailable & (P>anchor[:,None]),distance,np.inf)
                sides=np.where((P[first]<anchor)[:,None],right,left)
                dist[ix,first]=np.inf
                second=np.where(np.isfinite(sides.min(1)) & (P[first]!=anchor),sides.argmin(1),dist.argmin(1))
                assert np.all(second!=first) and unavailable[ix,second].all()
                return first,second
            reserved=unavailable[:,y.argmin()]
            for name,anchor in [('continuous',x),('neighbor_low',P[inc])]:
                q,r=check_location(anchor)
                assert np.array_equal(q,files[name])
                val=np.minimum(y[inc],y[q])
                if name=='continuous':
                    assert (val[np.isin(mask,MIDPOINTS)]==y.min()).all()
                second=np.minimum(val,y[r])
                for group,cond in [('all',np.ones(len(y[inc]),bool)),('reserved_best',reserved)]:
                    results.append(dict(frequency_kHz=f,spot_um=d,group=group,anchor=name,
                        n=cond.sum(),hits0=(y[inc[cond]]==y.min()).sum(),
                        hits1=(val[cond]==y.min()).sum(),hits2=(second[cond]==y.min()).sum(),
                        mean_total2=n[cond].mean()+2 if cond.any() else ''))
            # Independently recompute nominations using non-queryable reserved scores.
            rng=np.random.default_rng(321+c)
            for i in rng.choice(POOL,32,replace=False):
                def guarded(j):
                    assert not unavailable[i,j]
                    return y[j]
                ids=tuple(AVAILABLE[mask[i]])
                order,_,_=search(tuple(start[i]),ids,guarded)
                assert BITS[list(order)].sum()==files['observed_mask'][i]
                gp=fit({j:y[j] for j in order})
                check=P[files['continuous'][i]]
                assert abs(predict(gp,np.array([check]))[0][0]-files['prediction_nm'][i])<1e-8
            decisions+=len(n)
    save('two_checks',results)
    return f'{decisions:,} endpoint-preserving replays had disjoint observed and reserved masks. Each follow-up arm queried only reserved measurements.'


def proof(y):
    rows=read(OUT/'classic_continuous.csv')
    val=next(r for r in rows if r['model']=='all_observed' and float(r['length_W'])==LENGTH)
    x=float(val['candidate_W'])
    order,t,_=search(CLASSIC,FULL,y.__getitem__)
    assert t==9
    gp=fit({i:y[i] for i in order})
    knots,_,alpha,_,_,ell=gp
    r=np.sqrt(5)*np.abs(x-knots)/ell
    first=-5/(3*ell**2)*((x-knots)*(1+r)*np.exp(-r))@alpha
    second=-5/(3*ell**2)*((1+r-r*r)*np.exp(-r))@alpha
    assert abs(first)<1e-5 and second>0
    mesh=np.linspace(P[0],P[-1],13*4096+1)
    independent=np.inf
    next_bound,next_power=np.inf,None
    for chunk in np.array_split(mesh,40):
        mean,sd=predict(gp,chunk)
        independent=min(independent,mean.min())
        lcb=mean-2*sd
        if lcb.min()<next_bound:
            next_bound,next_power=lcb.min(),chunk[lcb.argmin()]
    best=float(val['predicted_nm'])
    lower=float(val['mesh_min_nm'])-float(val['objective_bound_nm'])
    assert lower<=independent<=best+.00001
    candidates=np.array([x,next_power])
    m,s=predict(gp,candidates)
    assert (m-2*s < min(y[list(order)])).all()
    lower_grid=search(CLASSIC,FULL,y.__getitem__)[2][-1][3]
    assert lower_grid>min(y[list(order)])
    save('domain_change',[dict(decision=label,power_W=p,prediction_nm=u,model_sd_nm=v,
                        lower_nm=u-2*v,grid_lower_nm=lower_grid,incumbent_nm=min(y[list(order)]))
                        for label,p,u,v in zip(['best_mean','lowest_lcb_on_fine_mesh'],candidates,m,s)])
    knot=np.searchsorted(P,EXTRA_POWER)
    tests=[]
    for name,px,py in [('A',P,y),('B',np.insert(P,knot,EXTRA_POWER),np.insert(y,knot,EXTRA_SCORE))]:
        assert np.array_equal(smooth(P,px,py),y)
        synthetic=smooth(np.array([x]),px,py)[0]
        tests.append(dict(curve=name,proposal_W=x,gp_mean_nm=best,
                          hypothetical_nm=synthetic,hypothetical_min_W=px[py.argmin()],
                          hypothetical_min_nm=py.min(),gain_vs_best_measured_nm=y.min()-synthetic))
    assert tests[0]['gain_vs_best_measured_nm']<0<tests[1]['gain_vs_best_measured_nm']
    save('counterexample_at_proposal',tests)
    save('classic_certificate',[dict(candidate_W=x,derivative=first,second_derivative=second,
               gp_lower_nm=lower,gp_upper_nm=best,finer_mesh_min_nm=independent)])
    return f'Classic case derivative {first:.3g}, curvature {second:.5g}, GP objective bracket [{lower:.9f}, {best:.9f}] nm. Both conflicting hypothetical responses verified.'


def main():
    if not __debug__:
        raise RuntimeError('Python assertions required.')
    y=load()
    messages=[full_checks(y),check_masks(y),proof(y[0])]
    log=''.join('PASS   '+s+'\n' for s in messages)
    print(log)
    (OUT/'checks.txt').write_text(log,encoding='utf-8')


if __name__=='__main__':
    main()
