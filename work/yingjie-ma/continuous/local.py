"""Paired comparison using a measured bracket and one additional reserved query."""
import numpy as np
from pipeline import CONDITIONS, P, OUT, load, save, certified, bracket
from masks import BITS, HIDDEN, POOL


def main():
    data=load()
    rows=[]
    controls=[]
    for c,(f,d) in enumerate(CONDITIONS):
        with np.load(OUT/f'masks_{f}_{d}.npz') as z:
            history=z['observed_mask'].astype(int)
            current=z['best'].astype(int)
            mask=z['mask_index'].astype(int)
            ids=np.unique(history)
            keys={i:bracket(c,tuple(np.flatnonzero(BITS&i)),data) for i in ids}
            minima=certified([v for v in keys.values() if v is not None],data)
            bounded={i:(c,tuple(np.flatnonzero(BITS&i)),k[2],k[3]) for i,k in keys.items() if k is not None}
            constrained=certified(bounded.values(),data)
            anchors=np.full((1<<14,3),np.nan)
            quad=np.full(1<<14,np.nan)
            restricted=np.full(1<<14,np.nan)
            for i,k in keys.items():
                if k is not None:
                    anchors[i]=(P[k[2]],minima[k]['candidate_W'],P[k[3]])
                    restricted[i]=constrained[bounded[i]]['candidate_W']
                    a,b,e=k[1]
                    va,vb,ve=data[c,[a,b,e]]
                    left_slope=(vb-va)/(P[b]-P[a])
                    right_slope=(ve-vb)/(P[e]-P[b])
                    coeff=(right_slope-left_slope)/(P[e]-P[a])
                    assert coeff>0
                    quad[i]=np.clip((P[a]+P[b]-left_slope/coeff)/2,P[a],P[e])
            left,local,right=anchors[history].T
            covered=np.isfinite(local)
            reserved=HIDDEN[mask]
            inside=reserved & (P>left[:,None]) & (P<right[:,None])
            q=np.where(reserved,np.abs(P-local[:,None]).round(10),np.inf).argmin(1)
            assert reserved[np.arange(POOL)[covered],q[covered]].all()
            # No reserved outcomes enter the fit or the projection.
            arms={'local':q,'global':z['continuous'].astype(int),
                  'neighbor':z['neighbor_low'].astype(int)}
            y=data[c]
            assert np.allclose(y[current],np.where((history[:,None]&BITS)!=0,y,np.inf).min(1))
            eligible=inside.any(1)
            for arm,x in [('local',local),('global_in_bracket',restricted[history]),
                          ('quadratic',quad[history]),('neighbor_low',P[current]),('neighbor_high',P[current])]:
                dist=np.where(inside,np.abs(P-x[:,None]).round(10),np.inf)
                p=dist.argmin(1) if arm!='neighbor_high' else len(P)-1-dist[:,::-1].argmin(1)
                assert inside[np.arange(POOL)[eligible],p[eligible]].all()
                for group,sub in [('inside',eligible),('inside_reserved_best',inside[:,y.argmin()])]:
                    val=np.minimum(y[p[sub]],y[current[sub]])
                    controls.append(dict(frequency_kHz=f,spot_um=d,subset=group,arm=arm,n=int(sub.sum()),
                          exact_before=int((y[current[sub]]==y.min()).sum()),hits=int((val==y.min()).sum()),
                          near=int((val<=1.05*y.min()).sum()),gain_nm=float((y[current[sub]]-val).sum()),
                          distance_W=float(np.sum(abs(x[sub]-P[p[sub]])))))
            for tag,subset in [('bracket',covered),('inside',inside.any(1)),
                               ('inside_reserved_best',inside[:,y.argmin()])]:
                for arm,p in arms.items():
                    value=np.minimum(y[p],y[current])
                    rows.append(dict(frequency_kHz=f,spot_um=d,subset=tag,arm=arm,
                        n=int(subset.sum()),exact_before=int((y[current[subset]]==y.min()).sum()),
                        hits=int((value[subset]==y.min()).sum()),near=int((value[subset]<=1.05*y.min()).sum()),
                        gain_nm=float((y[current[subset]]-value[subset]).sum())))
    overview=[]
    for tag in ('bracket','inside','inside_reserved_best'):
        for arm in ('local','global','neighbor'):
            part=[r for r in rows if r['arm']==arm and r['subset']==tag]
            stats={k:sum(r[k] for r in part) for k in ('n','exact_before','hits','near','gain_nm')}
            overview.append(dict(subset=tag,arm=arm,**stats,exact_pct=100*stats['hits']/stats['n']))
    paired=[]
    for sub,arm in sorted({(r['subset'],r['arm']) for r in controls}):
        sums={k:sum(r[k] for r in controls if r['subset']==sub and r['arm']==arm)
              for k in ('n','exact_before','hits','near','gain_nm','distance_W')}
        paired.append(dict(subset=sub,arm=arm,**sums,exact_pct=100*sums['hits']/sums['n'],
                           mean_offset_W=sums['distance_W']/sums['n']))
    save('same_interval',paired)
    save('same_interval_conditions',controls)
    save('local_by_condition',rows)
    save('local_summary',overview)
    print('Paired three-point comparison',overview[0]['n'],'eligible replays')


if __name__=='__main__':
    main()
