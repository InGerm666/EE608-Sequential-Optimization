"""Discrete search, observable stopping and continuous minimization on frozen histories."""
import csv
from itertools import combinations
from pathlib import Path
import sys
from time import perf_counter, sleep

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out' / 'continuous'
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE.parent / 'stopping'))
from model import CONDITIONS, P, load, matern

STEP = 1.835
LENGTH = 2 * STEP
N = len(P)
SUB = 2048
FULL = tuple(range(N))
CLASSIC = (1, 2, 3)
MASKS = {'even': (0, 2, 4, 6, 8, 10, 12, 13), 'odd': (0, 1, 3, 5, 7, 9, 11, 13)}


def save(name, rows):
    path = OUT / (name + '.csv')
    temp = path.with_suffix('.tmp')
    with temp.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def powers(seq):
    return ' '.join(f'{P[j]:.3f}' for j in seq)


def fit(seen, length=LENGTH):
    """Return an affine GP mean in raw score units and the observed sample scale."""
    ids = np.array(sorted(seen))
    x = P[ids]
    v = np.array([seen[i] for i in ids])
    center = v.mean()
    system = matern(x, x, length) + np.eye(len(x))*1e-6
    alpha = np.linalg.solve(system, v-center)
    return x, center, alpha, system, max(v.std(), 1e-8), length


def predict(gp, query):
    x, center, alpha, system, scale, length = gp
    k = matern(x, np.asarray(query), length)
    sd = scale*np.sqrt(np.maximum(1-(k*np.linalg.solve(system,k)).sum(0),0))
    return center + alpha@k, sd


def decision(seen, available):
    pool = np.array([i for i in available if i not in seen])
    if not pool.size:
        return None, np.inf, True
    gp = fit(seen)
    mu, sd = predict(gp, P[pool])
    lower = mu - 2*sd
    q = np.flatnonzero(lower <= lower.min()+1e-12*gp[4])[0]
    return int(pool[q]), float(lower.min()), bool(lower.min() >= min(seen.values()))


def search(start, available, reveal, extend=False):
    """Run online. Optionally continue a separate fixed-budget path after freezing."""
    assert len(set(start)) == 3 and set(start).issubset(available)
    seen = {i: float(reveal(i)) for i in start}
    stop = None
    history = []
    while True:
        j, bound, done = decision(seen, available)
        best = min(seen, key=lambda i:(seen[i], i))
        history.append((len(seen), best, j, bound, done))
        if done and stop is None:
            stop = len(seen)
        if j is None or (done and not extend):
            break
        assert j in available and j not in seen
        seen[j] = float(reveal(j))
    assert stop is not None
    return tuple(seen), stop, history


def run_phase_one(y):
    records, budgets, summary, trace = [], [], [], []
    for c, (f, d) in enumerate(CONDITIONS):
        meta = dict(frequency_kHz=f, spot_um=d)
        paths = []
        stops = []
        for start in combinations(FULL, 3):
            order, stop, history = search(start, FULL, y[c].__getitem__, extend=True)
            assert sorted(order) == list(FULL)
            paths.append(order)
            stops.append(stop)
            records.append((c,start,order[:stop]))
            if c == 0 and start == CLASSIC:
                for t,best,j,bound,done in history[:stop-2]:
                    trace.append(dict(total=t,last_W=P[order[t-1]],last_nm=y[c,order[t-1]],
                                      best_W=P[best],best_nm=y[c,best],lower_nm=bound,
                                      next_W='' if done else P[j],stop=int(done)))
        # Only the evaluator below uses the minimum of the entire sweep.
        v = y[c,np.array(paths)]
        best = np.minimum.accumulate(v, axis=1)
        ref = y[c].min()
        hits = best == ref
        first = np.maximum(3, hits.argmax(1)+1)
        seen = best[np.arange(len(v)),np.array(stops)-1]
        assert np.array_equal(first<=stops,seen==ref)
        for subset, take in [('all',np.ones(len(v),bool)),('miss_exact',first>3)]:
            for t in range(3,15):
                val = best[take,t-1]
                budgets.append(dict(**meta,subset=subset,n=len(val),total=t,extra=t-3,
                    exact=int((val==ref).sum()),near=int((val<=1.05*ref).sum()),
                    exact_pct=100*np.mean(val==ref),near_pct=100*np.mean(val<=1.05*ref)))
            row = [r for r in budgets if r['subset']==subset and r['frequency_kHz']==f and r['spot_um']==d]
            summary.append(dict(**meta,subset=subset,n=take.sum(),best_W=P[y[c].argmin()],
                best_nm=ref,mean_first_hit=first[take].mean(),
                exact_total90=min(r['total'] for r in row if r['exact']*10>=r['n']*9),
                near_total90=min(r['total'] for r in row if r['near']*10>=r['n']*9),
                mean_stop=np.mean(np.asarray(stops)[take]),
                stop_exact=int(np.sum(seen[take]==ref)),stop_near=int(np.sum(seen[take]<=1.05*ref)),
                stop_exact_pct=100*np.mean(seen[take]==ref),stop_near_pct=100*np.mean(seen[take]<=1.05*ref)))
    save('budgets',budgets)
    save('search_summary',summary)
    save('classic_search',trace)
    return records


def certified(fit_keys,y,length=LENGTH):
    """Bound continuous objective error via a uniform second derivative bound.

    The lattice contains every knot and interval endpoint. Interpolation between
    two lattice samples errs by at most M h^2/8. Refinement only improves the upper bound.
    """
    keys = sorted(set(fit_keys))
    out = {}
    mesh = np.linspace(P[0],P[-1],(N-1)*SUB+1)
    h = STEP/SUB
    kernel = matern(P,mesh,length)
    for begin in range(0,len(keys),32):
        block = keys[begin:begin+32]
        weights = np.zeros((len(block),N))
        gps = []
        for i,(c,ids,lo,hi) in enumerate(block):
            gp = fit({j:y[c,j] for j in ids},length)
            weights[i,list(ids)] = gp[2]
            gps.append(gp)
        values = weights @ kernel
        for i,key in enumerate(block):
            c,ids,lo,hi = key
            gp = gps[i]
            a,b = lo*SUB,hi*SUB
            row = values[i]
            j = a+np.argmin(row[a:b+1])
            base = row[j]+gp[1]
            p = mesh[j]
            if a<j<b:
                curvature = row[j-1]+row[j+1]-2*row[j]
                if curvature>0:
                    p += np.clip(0.5*h*(row[j-1]-row[j+1])/curvature,-h/2,h/2)
            mu,sd = predict(gp,np.array([mesh[j],p]))
            pick = np.argmin(mu)
            p = float([mesh[j],p][pick])
            m = float(mu[pick])
            M = 5*np.abs(gp[2]).sum()/(3*length**2)
            error = M*h*h/8
            # Check numerical consistency with the mesh evaluation.
            assert m<=base+1e-8 and base-error-1e-8<=m
            out[key] = dict(candidate_W=p,predicted_nm=m,model_sd_nm=sd[pick],
                mesh_min_nm=base,curvature_bound=M,objective_bound_nm=error,
                endpoint=int(abs(p-P[lo])<1e-8 or abs(p-P[hi])<1e-8))
    return out


def full_key(c,ids):
    return c,tuple(sorted(ids)),0,N-1


def bracket(c,ids,y):
    s = sorted(ids)
    i = s.index(min(s,key=lambda j:(y[c,j],j)))
    if i==0 or i==len(s)-1:
        return None
    return c,tuple(s[i-1:i+2]),s[i-1],s[i+1]


def phase_two(y,records):
    keys=set()
    for c,start,ids in records:
        keys.add(full_key(c,ids))
        local=bracket(c,ids,y)
        if local is not None:
            keys.add(local)
    solved=certified(keys,y)
    rows,examples=[],[]
    for c,start,ids in records:
        best=min(ids,key=lambda j:(y[c,j],j))
        local=bracket(c,ids,y)
        solution=solved[full_key(c,ids)]
        p=solution['candidate_W']
        f,d=CONDITIONS[c]
        k=solved[local] if local else {}
        rows.append(dict(frequency_kHz=f,spot_um=d,start_W=powers(start),stop=len(ids),
            observed_W=powers(ids),best_observed_W=P[best],best_observed_nm=y[c,best],
            **solution,extrapolation=int(p<P[min(ids)]-1e-8 or p>P[max(ids)]+1e-8),
            bracket_W=powers(local[1]) if local else '',local_W=k.get('candidate_W',''),
            local_nm=k.get('predicted_nm',''),local_bound_nm=k.get('objective_bound_nm',''),
            actual_grid_min_W=P[y[c].argmin()],observed_exact=int(y[c,best]==y[c].min())))
        if c==0 and start==CLASSIC:
            for label,model_key in [('all_observed',full_key(c,ids)),('three_neighbors',local)]:
                for ell in (STEP,LENGTH,4*STEP):
                    r=certified([model_key],y,ell)[model_key] if ell!=LENGTH else solved[model_key]
                    examples.append(dict(model=label,length_W=ell,observed_W=powers(model_key[1]),**r))
    save('frozen_recommendations',rows)
    save('classic_continuous',examples)
    return rows


def hidden_trials(y):
    plans=[]
    for c in range(len(y)):
        for name,available in MASKS.items():
            hidden=tuple(j for j in FULL if j not in available)
            for start in combinations(available,3):
                def reveal(i):
                    assert i in available
                    return y[c,i]
                path,t,_=search(start,available,reveal)
                assert t==len(path) and not (set(path)&set(hidden))
                plans.append(('stop',name,c,start,path,hidden))
            plans.append(('all_eight',name,c,(),available,hidden))
    keys=[full_key(c,ids) for _,_,c,_,ids,_ in plans]
    curves=certified(keys,y)
    choices=[]
    for plan,key in zip(plans,keys):
        mode,name,c,start,ids,hidden=plan
        seen={i:y[c,i] for i in ids}
        best=min(seen,key=lambda i:(seen[i],i))
        x=curves[key]['candidate_W']
        def nearest(p):
            return min(hidden,key=lambda j:(round(abs(P[j]-p),10),j))
        recommended=nearest(x)
        control=nearest(P[best])
        mu,sd=predict(fit(seen),P[list(hidden)])
        choices.append((plan,curves[key],best,recommended,control,mu,sd))
    # Reveal the reserved scores only once all proposals are fixed.
    rows,checks=[],[]
    for (mode,name,c,start,ids,hidden),result,best,r,b,mu,sd in choices:
        f,d=CONDITIONS[c]
        old=y[c,best]
        ref=min(y[c])
        val=min(old,y[c,r])
        ctrl=min(old,y[c,b])
        base=dict(mode=mode,split=name,frequency_kHz=f,spot_um=d,start_W=powers(start),
                  observed_W=powers(ids),first_stage=len(ids),total_with_check=len(ids)+1)
        for i,m,s in zip(hidden,mu,sd):
            checks.append(dict(**base,heldout_W=P[i],prediction_nm=m,sd_nm=s,actual_nm=y[c,i],
                               error_nm=m-y[c,i],selected=int(i==r)))
        rows.append(dict(**base,best_observed_W=P[best],before_nm=old,**result,check_W=P[r],
                offset_W=abs(P[r]-result['candidate_W']),check_prediction_nm=mu[hidden.index(r)],
                check_nm=y[c,r],after_nm=val,control_W=P[b],control_nm=y[c,b],
                after_control_nm=ctrl,available_to_improve=int(old>y[c,list(hidden)].min()),
                improve=int(val<old),control_improve=int(ctrl<old),exact_before=int(old==ref),
                exact_after=int(val==ref),exact_control=int(ctrl==ref),nearest_same=int(r==b),
                best_grid_nm=ref,relative_gap_pct=100*(val/ref-1)))
    save('midpoint_trials',rows)
    save('heldout_predictions',checks)
    sums=[]
    for mode in ('stop','all_eight'):
        for cond in (*CONDITIONS,None):
            s=[r for r in rows if r['mode']==mode and
               (cond is None or (r['frequency_kHz'],r['spot_um'])==cond)]
            preds=[r for r in checks if r['mode']==mode and
               (cond is None or (r['frequency_kHz'],r['spot_um'])==cond)]
            f,d=cond or ('pooled','pooled')
            counts={k:sum(r[k] for r in s) for k in ('available_to_improve','improve','control_improve',
                   'exact_before','exact_after','exact_control','nearest_same')}
            sums.append(dict(mode=mode,frequency_kHz=f,spot_um=d,n=len(s),**counts,
                mean_stop=np.mean([r['first_stage'] for r in s]),
                mean_offset_W=np.mean([r['offset_W'] for r in s]),
                prediction_mae_nm=np.mean([abs(r['error_nm']) for r in preds]),
                check_mae_nm=np.mean([abs(r['check_prediction_nm']-r['check_nm']) for r in s]),
                mean_gain_nm=np.mean([r['before_nm']-r['after_nm'] for r in s]),
                mean_control_gain_nm=np.mean([r['before_nm']-r['after_control_nm'] for r in s])))
    save('midpoint_summary',sums)
    return rows


def main():
    timer=perf_counter()
    y=load()
    records=run_phase_one(y)
    print('Stage 1',len(records),round(perf_counter()-timer,2),'s',flush=True)
    sleep(.15)
    rows=phase_two(y,records)
    print('Stage 2',len(rows),'max objective bound',max(r['objective_bound_nm'] for r in rows),flush=True)
    sleep(.15)
    hidden=hidden_trials(y)
    print('Adaptive plus unique all-eight checks',len(hidden),'wall time',round(perf_counter()-timer,2),'s')


if __name__=='__main__':
    main()
