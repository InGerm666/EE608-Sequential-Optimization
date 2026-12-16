"""Fixed-budget sensitivity analysis on a single previously inspected grid.

Run .venv/bin/python -B work/yingjie-ma/smoothing/joint_compare.py.
Every policy uses the same GP and recommends its lowest mean over the 42 cells.
Highest-first is a descriptive, label-blind order with all frequency tie orders.
No policy receives the evaluator's optimum. These are retrospective comparisons.
"""
from itertools import combinations, permutations
import csv
from joint_search import oracle, kernel, LENGTHS, X, np, P, OUT, label, read
from model import improvement

REPORT=OUT/'comparison'
REPORT.mkdir(exist_ok=True)
FIRST=np.array(list(combinations(range(len(P)),3)))
ORDERS=list(permutations(range(3)))
MIX=np.vstack([FIRST+len(P)*np.array(order) for order in ORDERS])
CELLS=np.arange(len(X))
METHODS={'GP-mean':0.,'LCB-0.5':.5,'LCB-1':1.,'LCB-2':2.,'LCB-4':4.,'EI':None,
         'check-frequency':None,'check-pick':None, 'check-repeat':None,
         'edges-nearest':None, 'edges-nearest-lcb':None, 'edges-lcb':None}


def save(tag,records):
    with (REPORT/(tag+'.csv')).open('w',newline='') as stream:
        out=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)


def trial_paths(starts,query,k,policy,limit,order=None):
    n=len(starts)
    rows=np.arange(n)
    ids=starts.copy()
    if policy.startswith('edges-'):
        # This comparison assumes all starts lie in a single frequency row.
        levels=np.unique(ids//len(P))
        assert len(levels)==1
        edges=[j for j in CELLS if j//len(P)!=levels[0] and j%len(P) in (0,len(P)-1)]
        assert len(edges)==4
    recs=[]; bests=[]
    tested=np.zeros((n,len(X)),bool)
    tested[rows[:,None],ids]=True
    if order is not None:
        # Descending power, fixed frequency tie ordering. No score input.
        priority=-(CELLS%len(P))*3 + np.argsort(order)[CELLS//len(P)]
    for t in range(3,limit+1):
        idx=np.sort(ids,axis=1)
        assert (np.diff(idx,axis=1)>0).all()
        v,s=query(idx)
        center=v.mean(1,keepdims=True)
        scale=np.maximum(1e-8,v.std(1,keepdims=True))
        A=k[idx[:,:,None],idx[:,None,:]]+np.eye(t)*((s/scale)**2+1e-6)[:,:,None]
        cross=k[idx,:]
        w=np.linalg.solve(A,cross)
        m=center+np.einsum('bi,bij->bj',v-center,w)
        std=scale*np.sqrt(np.maximum(0,1-(cross*w).sum(1)))
        r=m.argmin(1)
        recs.append(r)
        bests.append(idx[rows,v.argmin(1)])
        if t==limit:
            break
        if order is not None:
            acquisition=priority[None,:]
        elif policy=='EI':
            acquisition=-improvement(v.min(1,keepdims=True)-m,std)
        elif policy.startswith('edges-'):
            if t-3 < len(edges):
                acquisition=np.where(CELLS==edges[t-3],0.,np.inf)[None,:]
            elif policy=='edges-lcb':
                acquisition=m-2*std
            else:
                # Use grid distance to the best actual observation, not to a known global optimum.
                best=bests[-1][:,None]
                dist=(best%len(P)-CELLS%len(P))**2+(best//len(P)-CELLS//len(P))**2
                acquisition=dist.astype(float)
                if policy=='edges-nearest-lcb':
                    least=np.where(tested,np.inf,dist).min(1,keepdims=True)
                    acquisition=np.where(dist==least,m-2*std,np.inf)
        elif policy in ('check-frequency','check-pick','check-repeat'):
            acquisition=m-2*std
            same_power=(r[:,None]%len(P))==(CELLS[None,:]%len(P))
            if policy=='check-pick':
                same_power=CELLS[None,:]==r[:,None]
            use=(same_power & ~tested).any(1)
            if policy=='check-repeat':
                use &= (r==recs[-2]) if t>3 else False
            acquisition=np.where(use[:,None]&~same_power,np.inf,acquisition)
        else:
            acquisition=m-METHODS[policy]*std
        q=np.where(tested,np.inf,acquisition).argmin(1)
        assert not tested[rows,q].any()
        tested[rows,q]=True
        ids=np.column_stack((ids,q))
    return ids,np.stack(recs,1),np.stack(bests,1)


def experiment():
    fn=oracle()
    table=np.array([fn(j) for j in CELLS])
    def query(requested):
        # Release only observations at this policy's queried coordinates.
        return table[requested,0],table[requested,1]
    k=kernel(LENGTHS)
    paths={}
    for policy in METHODS:
        paths[('40k',policy)]=trial_paths(FIRST,query,k,policy,27)
    for freq in (60,80):
        for policy in ('LCB-2','edges-nearest','edges-nearest-lcb'):
            paths[(str(freq)+'k',policy)]=trial_paths(FIRST+(freq//20-2)*14,query,k,policy,27)
    for ell in (10,40):
        paths['40k',f'LCB-2-ell{ell}']=trial_paths(FIRST,query,kernel((LENGTHS[0],ell)),'LCB-2',27)
    high=[trial_paths(FIRST,query,k,'high',13,o) for o in ORDERS]
    paths['40k','high']=tuple(np.vstack(items) for items in zip(*high))
    for method in ['LCB-2','LCB-1','EI','GP-mean']:
        parts=[trial_paths(group,query,k,method,26) for group in np.split(MIX,len(ORDERS))]
        paths['mixed',method]=tuple(np.vstack(items) for items in zip(*parts))
    scores=table[:,0]
    winner=scores.argmin()
    ref=read(OUT/'joint_budgets.csv')
    summary=[]; ranks=[]; budgets=[]; trace=[]; trajectory_counts=[]
    for (opening,policy),(ids,rec,observed) in paths.items():
        # Outcomes score frozen runs. The mixed-start subset excludes a lucky initial hit.
        affected=(ids[:,:3]==winner).any(1)
        if opening=='40k' and policy in ('edges-nearest','edges-nearest-lcb','LCB-2','high'):
            assert np.array_equal(ids[:364,:3],FIRST)
            for t in (7,8,9,10,13):
                orders,counts=np.unique(ids[:,3:t],axis=0,return_counts=True)
                trajectory_counts.append(dict(policy=policy,total=t,n=len(ids),
                    distinct_suffixes=len(orders),most_common_count=counts.max(),
                    most_common_queries=' | '.join(label(i) for i in orders[counts.argmax()])))
        if opening=='40k' and policy in ('edges-nearest','LCB-2','check-repeat'):
            sample=int(np.where((ids[:,:3]==[4,6,8]).all(1))[0][0])
            for j in range(rec.shape[1]):
                t=j+3
                trace.append(dict(method=policy,n=t,new_query=label(ids[sample,t-1]) if t>3 else '',
                            measured_best=label(observed[sample,j]),model_pick=label(rec[sample,j]),
                            gap_nm=scores[rec[sample,j]]-scores[winner]))
        subsets={'all':np.ones(len(ids),bool)}
        if affected.any():
            subsets['miss']=~affected
        for tag,mask in subsets.items():
            a=rec[mask]
            b=observed[mask]
            c=ids[mask]
            panel=[]
            for j in range(a.shape[1]):
                t=j+3
                r=a[:,j]; inc=b[:,j]
                gaps=scores[r]-scores[winner]
                hits=(r==winner).sum()
                row=dict(opening=opening,method=policy,subset=tag,n=len(r),total=t,
                    exact=hits,exact_pct=100*hits/len(r),
                    near_pct=100*np.mean(gaps<=.05*scores[winner]),gap_nm=gaps.mean(),
                    best_measured_pct=100*np.mean(inc==winner),
                    best_measured_gap_nm=(scores[inc]-scores[winner]).mean(),
                    recommended_but_unseen_pct=100*np.mean(~(c[:,:t]==r[:,None]).any(1)))
                if opening=='40k' and policy=='LCB-2':
                    assert hits==int(ref[j]['model_hits'])
                    assert abs(row['gap_nm']-float(ref[j]['mean_gap_nm']))<1e-8
                if opening=='40k' and policy in ('LCB-2','LCB-1','GP-mean','EI'):
                    for ix in np.unique(r):
                        ranks.append(dict(method=policy,t=t,cell=label(ix),score_nm=scores[ix],
                                          count=(r==ix).sum(),fraction_pct=100*np.mean(r==ix)))
                panel.append(row)
            summary.extend(panel)
            def threshold(key):
                return next((z['total'] for z in panel if z[key]>=90),None)
            budgets.append(dict(opening=opening,method=policy,subset=tag,n=len(r),tested_up_to=t,
                first_90=threshold('exact_pct'),first_near_90=threshold('near_pct'),
                first_measured_90=threshold('best_measured_pct')))
    save('budgets',summary);save('first90',budgets);save('recommended_cells',ranks)
    save('example',trace)
    save('query_diversity',trajectory_counts)


if __name__=='__main__':
    experiment()
