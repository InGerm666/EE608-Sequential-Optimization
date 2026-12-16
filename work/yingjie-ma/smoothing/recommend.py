"""Score the GP's recommendation after each trial and compare fourth-query options.

Run from the repo root with .venv/bin/python -B work/yingjie-ma/smoothing/recommend.py.
Each model sees only its own observed power-score pairs. The evaluator works on
frozen recommendation histories. One extra experiment costs one processed field.
"""
import csv
from itertools import combinations
from statistics import mean, stdev
from pathlib import Path
from compare import np, P, FULL, CLASSIC, CONDITIONS, K, load
from online import NOISE, refit
from model import ROOT, read
from pipeline import predict

OUT = Path(__file__).resolve().parents[1]/'out'/'recommendation'
OUT.mkdir(parents=True,exist_ok=True)
STARTS = np.array(list(combinations(FULL,3)))
N = len(STARTS)
ROWS = np.arange(N)
COLS = np.arange(len(P))
SIGMAS = (0,1,2,5,10)
SHAPES = ('decreasing','middle_best','other')
LO, MD, HI = STARTS.T
INSIDE = (COLS>LO[:,None]) & (COLS<HI[:,None])
HIGHER = COLS>HI[:,None]
BOTH = (HI-LO>2)&(HI<13)


def save(name, records):
    with (OUT/(name+'.csv')).open('w', newline='') as f:
        wr = csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
        wr.writeheader()
        wr.writerows(records)


def propose(ids, vals, noise):
    # Fixed Matérn-5/2 length of two intervals. Raw nm for observation SD.
    pos=ids.argsort(axis=1)
    idx=np.take_along_axis(ids,pos,axis=1)
    v=np.take_along_axis(vals,pos,axis=1)
    assert (np.diff(idx,axis=1)>0).all()
    center=v.mean(1,keepdims=True)
    scale=v.std(1,keepdims=True).clip(1e-8)
    cross=K[idx,:]
    # Per-area uncertainty is supplied only for already sampled rows, in ids order.
    sig=np.take_along_axis(noise,pos,axis=1) if np.ndim(noise) else noise
    mat=K[idx[:,:,None],idx[:,None,:]] + np.eye(idx.shape[1])*(1e-6+(sig/scale)**2)[:,:,None]
    weights=np.linalg.solve(mat,cross)
    mu=center+np.einsum('bi,bij->bj',v-center,weights)
    sd=scale*np.sqrt((1-(cross*weights).sum(1)).clip(0))
    rec=(mu<=mu.min(1,keepdims=True)+scale*1e-12).argmax(1)
    lcb=mu-2*sd
    lcb[np.arange(len(idx))[:,None],idx]=np.inf
    return rec,lcb,scale,mu,sd


def best_allowed(lcb, scale, allowed=True):
    bound=np.where(allowed,lcb,np.inf)
    return (bound<=bound.min(1,keepdims=True)+scale*1e-12).argmax(1)


def run(reveal, noise):
    ids=STARTS.copy()
    vals=reveal(ids)
    proposals=[]; incumbent=[]; stops=np.full(N,14); ex=[]; flags=[]
    for t in range(3,15):
        sd_observed = noise(ids) if callable(noise) else noise
        rec,lcb,scale,mu,sd=propose(ids,vals,sd_observed)
        proposals.append(rec)
        incumbent.append(ids[ROWS,vals.argmin(1)])
        flags.append((rec[:,None]==ids).any(1))
        if t==14:
            break
        q=best_allowed(lcb,scale)
        assert not (q[:,None]==ids).any()
        stops[(stops==14)&(lcb.min(1)>=vals.min(1))]=t
        k=int(np.flatnonzero((STARTS==CLASSIC).all(1))[0])
        ex.append(dict(n=t,seen_W=' '.join(f'{v:.3f}' for v in P[ids[k]]),
                       model_choice_W=P[rec[k]],model_mean_nm=mu[k,rec[k]],
                       lowest_measured_W=P[incumbent[-1][k]],next_test_W=P[q[k]],
                       next_mean_nm=mu[k,q[k]],next_sd_nm=sd[k,q[k]],next_LCB_nm=lcb[k,q[k]],
                       stop_signal=int(stops[k]==t)))
        ids=np.column_stack((ids,q))
        vals=np.column_stack((vals,reveal(q)))
    assert (np.sort(ids,axis=1)==COLS).all()
    return ids,np.stack(proposals,1),np.stack(incumbent,1),np.stack(flags,1),stops,ex


def fourth(reveal,noise=NOISE):
    ids=STARTS.copy()
    vals=reveal(ids)
    a,b,c=vals.T
    shape=np.where((a>b)&(b>c),'decreasing',np.where((a>b)&(b<c),'middle_best','other'))
    rec,lcb,scale,mu,sd=propose(ids,vals,noise(ids) if callable(noise) else noise)
    pools={'unrestricted':np.ones_like(lcb,dtype=bool),'higher':HIGHER,'inside':INSIDE,
           'maximum':np.broadcast_to(COLS==13,lcb.shape)}
    results={}
    for policy,pool in pools.items():
        usable=np.isfinite(np.where(pool,lcb,np.inf).min(1))
        picked=best_allowed(lcb,scale,pool)
        j=picked[usable]
        assert not (ids[usable]==j[:,None]).any()
        assert pool[usable,j].all()
        four_ids=np.column_stack((ids[usable],j))
        rec4=propose(four_ids,np.column_stack((vals[usable],reveal(j))),
                     noise(four_ids) if callable(noise) else noise)[0]
        after=np.full(N,-1)
        after[usable]=rec4
        results[policy]=(np.where(usable,picked,-1),after)
    return shape,rec,results


def metrics(y,r,seen_best,seen,previous):
    score=y[r]
    gap=score-y.min()
    return dict(n=len(r),mean_gap_nm=gap.mean(),exact_pct=100*np.mean(gap==0),
        near5_pct=100*np.mean(score<=1.05*y.min()),queried_best_pct=100*np.mean(y[seen_best]==y.min()),
        incumbent_gap_nm=(y[seen_best]-y.min()).mean(),unmeasured_recommendation_pct=100*np.mean(~seen),
        improvement_nm=(y[previous]-score).mean(),better_pct=100*np.mean(score<y[previous]),
        same_pct=100*np.mean(score==y[previous]),worse_pct=100*np.mean(score>y[previous]))


def evaluate():
    data=load()
    budget=[]; shape_stats=[]; arms=[]; examples=[]; example_options=[]; checks=[]; extra=[]
    for panel,((f,d),y) in enumerate(zip(CONDITIONS,data)):
        field=dict(frequency_kHz=f,spot_um=d)
        shape,r3,results=fourth(y.__getitem__)
        for noise in SIGMAS:
            ids,rec,best,seen,stops,trace=run(y.__getitem__,noise)
            # No held-out score used to construct the choices above.
            target=y.argmin()
            miss=~(STARTS==target).any(1)
            if noise==NOISE:
                assert np.array_equal(r3,rec[:,0])
                assert np.array_equal(results['unrestricted'][0],ids[:,3])
                assert np.array_equal(results['unrestricted'][1],rec[:,1])
                if panel==0:
                    for item in trace:
                        i=int(np.where(P==item['model_choice_W'])[0][0])
                        j=int(np.where(P==item['next_test_W'])[0][0])
                        examples.append(dict(**item,actual_score_at_recommendation_nm=y[i],next_score_revealed_nm=y[j]))
                for s0 in [CLASSIC,(4,6,8)]:
                    if panel==0:
                        x0=np.array(s0)
                        base_vals={i:y[i] for i in x0}
                        _,gp,chosen,_,_,_=refit(base_vals,NOISE)
                        k=np.flatnonzero((STARTS==x0).all(1))[0]
                        assert ids[k,3]==chosen
                        for policy,(qs,rs) in results.items():
                            if qs[k]<0: continue
                            example_options.append(dict(start=' '.join(map(str,P[x0])),policy=policy,
                                rec3_W=P[r3[k]],rec3_J=y[r3[k]],test_W=P[qs[k]],test_J=y[qs[k]],
                                rec4_W=P[rs[k]],rec4_J=y[rs[k]]))
            for group,take in [('all',np.ones(N,bool)),('miss',miss)]:
                rows=ROWS[take]
                for t in range(3,16):
                    idx=t-3 if t<15 else stops[take]-3
                    pre=max(0,idx-1) if t<15 else np.maximum(0,idx-1)
                    budget.append(dict(**field,noise_nm=noise,group=group,t=t if t<15 else 'stop',
                        mean_trials=t if t<15 else stops[take].mean(),
                        **metrics(y,rec[rows,idx],best[rows,idx],seen[rows,idx],rec[rows,pre])))
        for s in ('all',*SHAPES):
            sel=np.ones(N,bool) if s=='all' else shape==s
            if not sel.any(): continue
            shape_stats.append(dict(**field,shape=s,n=sel.sum(),outside_low=(LO[sel]>target).sum(),
                outside_high=(HI[sel]<target).sum(),in_range=((LO[sel]<=target)&(HI[sel]>=target)).sum(),
                already_measured=(~miss[sel]).sum(),recommend_higher=(results['unrestricted'][0][sel]>HI[sel]).sum()))
            for tag,test in [('both_available',sel&BOTH),('all',sel)]:
                if not test.any(): continue
                for name,(q,r4) in results.items():
                    if (q[test]<0).any(): continue
                    before,after=y[r3[test]],y[r4[test]]
                    arms.append(dict(**field,shape=s,pool=tag,policy=name,n=test.sum(),
                        before_gap_nm=(before-y.min()).mean(),after_gap_nm=(after-y.min()).mean(),
                        before_exact_pct=(before==y.min()).mean()*100,after_exact_pct=(after==y.min()).mean()*100,
                        mean_gain_nm=(before-after).mean(),better_pct=100*(before>after).mean(),
                        same_pct=100*(before==after).mean(),worse_pct=100*(before<after).mean()))
        # A matched hidden-only diagnostic: neither model observes these 10 powers.
        q=results['unrestricted'][0]
        four=np.column_stack((STARTS,q))
        hidden=np.ones((N,len(P)),dtype=bool)
        hidden[ROWS[:,None],four]=False
        chosen=[]
        for ids0 in (STARTS,four):
            m=propose(ids0,y[ids0],NOISE)[3]
            chosen.append(np.where(hidden,m,np.inf).argmin(1))
        ref=np.where(hidden,y,np.inf).min(1)
        assert all(hidden[ROWS,j].all() for j in chosen)
        for n,j in enumerate(chosen,3):
            extra.append(dict(**field,n=N,t=n,mean_gap_nm=(y[j]-ref).mean(),
                exact_pct=100*(y[j]==ref).mean(),near5_pct=100*(y[j]<=1.05*ref).mean()))
        # Mask everything except each prefix and compare to the scalar implementation.
        ids,rec,_,_,_,_=run(y.__getitem__,NOISE)
        for i in range(0,N,13):
            for n in range(3,14):
                masked={j:y[j] for j in ids[i,:n]}
                _,gp,pick,_,_,_=refit(masked,NOISE)
                assert pick==ids[i,n]
                m=predict(gp,P)[0]
                assert m[rec[i,n-3]]<=m.min()+1e-9
                checks.append(1)
    save('by_condition',budget);save('fourth_by_condition',arms);save('shape_counts',shape_stats)
    save('example_trace',examples);save('example_options',example_options);save('held_out_by_condition',extra)
    def combine(rows,keys):
        groups={}
        for r in rows: groups.setdefault(tuple(r[k] for k in keys),[]).append(r)
        out=[]
        for key,sub in groups.items():
            n=sum(r['n'] for r in sub)
            vals={k:sum(r[k]*r['n'] for r in sub)/n for k in sub[0]
                  if k not in keys and k not in ('n','frequency_kHz','spot_um')}
            out.append(dict(zip(keys,key),n=n,**vals))
        return out
    summary=combine(budget,['noise_nm','group','t'])
    save('budgets',summary);save('fourth',combine(arms,['shape','pool','policy']))
    save('held_out',combine(extra,['t']))
    totals=[dict(shape=label,**{k:sum(r[k] for r in shape_stats if r['shape']==label)
            for k in list(shape_stats[0])[3:]}) for label in ('all',*SHAPES)]
    save('shape_totals',totals)
    assert totals[0]['n']==2184 and totals[0]['already_measured']==468
    assert totals[2]['n']==461 and totals[2]['in_range']==338
    base=next(r for r in summary if r['noise_nm']==5 and r['t']==8 and r['group']=='miss')
    assert abs(base['queried_best_pct']-100*1645/1716)<1e-9
    print(len(checks),'scalar prefix checks passed, 1645/1716 historical search hits matched.')


def omission():
    scans={}
    for row in read(ROOT/'data'/'hidden_wli.csv'):
        if row['Sa_5_10_um']:
            scans.setdefault(row['field'],[]).append((row['scan'],1000*float(row['Sa_5_10_um'])))
    rows=[]
    for r in read(ROOT/'data'/'candidates.csv'):
        f,d=int(r['frequency_kHz']),int(r['spot_um'])
        p=float(r['power_W'])
        readings=scans[r['field']]
        scores=[v for _,v in readings]
        for i,(scan,_) in enumerate(readings):
            rem=scores[:i]+scores[i+1:]
            rows.append(dict(freq=f,spot=d,power=p,omitted=scan,n=len(scores),
                original=mean(scores)+stdev(scores),remaining=mean(rem)+stdev(rem)))
    data=load()
    for entry in rows:
        y=data[CONDITIONS.index((entry['freq'],entry['spot']))].copy()
        j=int(np.where(P==entry['power'])[0][0])
        assert abs(y[j]-entry['original'])<1e-9
        entry['old_winner']=P[y.argmin()]
        y[j]=entry['remaining']
        entry['new_winner']=P[y.argmin()]
    assert len(rows)==558
    save('scan_sensitivity',rows)
    # This measures sensitivity to resampling the same field. It does not
    # estimate independent processing variation or modify the reference J.
    proxy=np.zeros_like(data)
    summaries=[]
    for c,(f,d) in enumerate(CONDITIONS):
        for j,p in enumerate(P):
            subset=[r for r in rows if (r['freq'],r['spot'],r['power'])==(f,d,p)]
            v=np.array([r['remaining'] for r in subset])
            proxy[c,j]=np.sqrt((len(v)-1)*np.mean((v-v.mean())**2))
            summaries.append(dict(frequency_kHz=f,spot_um=d,power_W=p,score_nm=data[c,j],
                n=len(v),jackknife_nm=proxy[c,j],min_leave_one_nm=v.min(),max_leave_one_nm=v.max()))
    save('field_uncertainty',summaries)
    robustness=[]
    comparisons=[]
    fresh=[]
    optional_stop=[]
    scan_arms=[]
    example_trials=[]
    fixed_paths=[run(y.__getitem__,NOISE)[0] for y in data]
    for method in (*SIGMAS,'scan_jackknife'):
        batches=[]
        for c,y in enumerate(data):
            sigma=proxy[c].__getitem__ if method=='scan_jackknife' else method
            ids,rec,incumbent,seen,stops,trace=run(y.__getitem__,sigma)
            ref=fixed_paths[c][:,3]
            if method=='scan_jackknife':
                if c==0:
                    example_trials=trace
                shape,initial,options=fourth(y.__getitem__,sigma)
                assert (initial==rec[:,0]).all()
                assert (options['unrestricted'][1]==rec[:,1]).all()
                for category in ('all','decreasing','middle_best'):
                    sel=np.ones(N,bool) if category=='all' else (shape==category)&BOTH
                    for method_name,(tested,r4) in options.items():
                        if not sel.any() or (tested[sel]<0).any():
                            continue
                        old,now=y[initial[sel]],y[r4[sel]]
                        scan_arms.append(dict(frequency_kHz=CONDITIONS[c][0],spot_um=CONDITIONS[c][1],
                            group=category,policy=method_name,n=len(now),hit=int((now==y.min()).sum()),
                            total_gap_nm=(now-y.min()).sum(),better=int((old>now).sum()),
                            same=int((old==now).sum()),worse=int((old<now).sum())))
                # Score both recommendations against the same unqueried set.
                mask=np.ones((N,len(P)),dtype=bool)
                mask[ROWS[:,None],ids[:,:4]]=False
                truth=np.where(mask,y,np.inf).min(1)
                for t in (3,4):
                    past=ids[:,:t]
                    mu=propose(past,y[past],proxy[c,past])[3]
                    choice=np.where(mask,mu,np.inf).argmin(1)
                    assert mask[ROWS,choice].all()
                    fresh.append(dict(condition=c,t=t,gap_nm=np.mean(y[choice]-truth),
                                      exact_pct=100*np.mean(y[choice]==truth)))
                sr=rec[ROWS,stops-3]
                optional_stop.append(dict(condition=c,mean_budget=stops.mean(),exact_pct=100*np.mean(y[sr]==y.min()),
                    near5_pct=100*np.mean(y[sr]<=1.05*y.min()),gap_nm=np.mean(y[sr]-y.min())))
                # Evaluate on full histories and on the same histories as the fixed 5 nm GP.
                for tag,order in [('online',ids),('frozen_5nm',fixed_paths[c])]:
                    for t in range(3,12):
                        subset=order[:,:t]
                        r=propose(subset,y[subset],proxy[c,subset])[0]
                        low=subset[ROWS,y[subset].argmin(1)]
                        if tag=='online':
                            assert np.array_equal(r,rec[:,t-3])
                        for group,sel in [('all',np.ones(N,bool)),('miss',~(STARTS==y.argmin()).any(1))]:
                            gaps=y[r[sel]]-y.min()
                            comparisons.append(dict(frequency_kHz=CONDITIONS[c][0],spot_um=CONDITIONS[c][1],
                                history=tag,group=group,t=t,n=sel.sum(),hit=(gaps==0).sum(),
                                exact_pct=100*np.mean(gaps==0),mean_gap_nm=gaps.mean(),
                                near5_pct=100*np.mean(gaps<=.05*y.min()),
                                queried_best_pct=100*np.mean(y[low[sel]]==y.min()),
                                incumbent_gap_nm=np.mean(y[low[sel]]-y.min()),
                                choice_unseen_pct=100*np.mean(~(subset[sel]==r[sel,None]).any(1))))
            for t in range(3,12):
                r=rec[:,t-3]
                batches.append(dict(method=method,t=t,exact_pct=100*np.mean(y[r]==y.min()),
                    mean_gap_nm=(y[r]-y.min()).mean(),near5_pct=100*np.mean(y[r]<=1.05*y.min()),
                    fourth_differs_pct=100*np.mean(ids[:,3]!=ref)))
        for t in range(3,12):
            selected=[r for r in batches if r['t']==t]
            robustness.append(dict(method=method,t=t,**{k:np.mean([r[k] for r in selected])
                for k in list(selected[0])[2:]}))
    save('sensitivity',robustness)
    save('scan_held_out',fresh)
    save('scan_stop',optional_stop)
    save('scan_fourth',scan_arms)
    save('scan_example',example_trials)
    save('scan_by_condition',comparisons)
    pooled=[]
    for tag in ('online','frozen_5nm'):
        for group in ('all','miss'):
            for t in range(3,12):
                ss=[r for r in comparisons if (r['history'],r['group'],r['t'])==(tag,group,t)]
                assert len(ss)==6 and len(set(r['n'] for r in ss))==1
                pooled.append(dict(history=tag,group=group,t=t,n=sum(r['n'] for r in ss),hit=sum(r['hit'] for r in ss),
                    **{k:np.mean([r[k] for r in ss]) for k in list(ss[0])[7:]}))
    save('scan_budgets',pooled)


if __name__=='__main__':
    evaluate()
    omission()
