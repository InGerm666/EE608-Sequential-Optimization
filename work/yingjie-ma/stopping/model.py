"""Finite-grid policies. Only the query callback can access a hidden score."""
import csv
from pathlib import Path
from itertools import combinations
from functools import lru_cache
from math import erfc, sqrt
from statistics import mean, stdev

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "out" / "stopping"
N = 14
P = np.round(9.125 + 1.835 * np.arange(N), 3)
CONDITIONS = ((40, 125), (60, 125), (80, 125), (40, 140), (40, 160), (40, 200))
STARTS = np.array(list(combinations(range(N), 3)), dtype=int)
LENGTHS = (1, 1.5, 2, 3, 4)
KAPPAS = (0, .5, 1, 1.5, 2, 3, 4)
SIMPLE = ("high", "ascending", "adaptive")
DEFAULT = "lcb_2_2"
GP = tuple(f"lcb_{l}_{k}" for l in LENGTHS for k in KAPPAS) + tuple(
    f"ei_{l}" for l in LENGTHS) + ("two_2", "linear_2_2")
NODES, WEIGHTS = np.polynomial.hermite.hermgauss(21)
NODES *= np.sqrt(2)
WEIGHTS /= np.sqrt(np.pi)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def save(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    file = OUT / name
    temp = file.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(file)


def load():
    scans = {}
    for r in read(ROOT / 'data/hidden_wli.csv'):
        d = scans.setdefault(r['field'], {})
        assert r['scan'] not in d
        d[r['scan']] = r['Sa_5_10_um']
    y = np.full((6, N), np.nan)
    count = 0
    for r in read(ROOT / 'data/candidates.csv'):
        c = CONDITIONS.index((int(r['frequency_kHz']), int(r['spot_um'])))
        j, = np.flatnonzero(P == float(r['power_W']))
        vals = [float(x)*1000 for x in scans[r['field']].values() if x]
        assert np.isnan(y[c,j]) and len(vals) >= 3
        y[c,j] = mean(vals) + stdev(vals)
        count += len(vals)
    assert count == 558 and np.isfinite(y).all() and (y>0).all()
    return y


def matern(x, z, length):
    r = np.sqrt(5)*abs(x[..., :, None]-z[..., None, :])/length
    return (1+r+r*r/3)*np.exp(-r)


@lru_cache(maxsize=1)
def matrices(length):
    # Build one geometry-only lookup per length. Zero weights for all unseen rows.
    ids = np.arange(N)
    k = matern(ids,ids,length)
    w = np.zeros((1<<N,N,N))
    sd = np.zeros((1<<N,N))
    masks = (np.arange(1<<N)[:,None] & (1<<ids)) != 0
    for n in range(3,N):
        rows, = np.where(masks.sum(1)==n)
        a = np.nonzero(masks[rows])[1].reshape(len(rows),n)
        b = np.nonzero(~masks[rows])[1].reshape(len(rows),N-n)
        cross = k[a[:,:,None],b[:,None,:]]
        sol = np.linalg.solve(k[a[:,:,None],a[:,None,:]]+1e-6*np.eye(n),cross)
        w[rows[:,None,None],a[:,:,None],b[:,None,:]] = sol
        sd[rows[:,None],b] = np.sqrt(np.maximum(1-(sol*cross).sum(1),0))
    return w,sd


def improvement(delta,sd):
    u = delta/np.maximum(sd,1e-14)
    p = np.fromiter((.5*erfc(-v/sqrt(2)) for v in u.flat),float,u.size).reshape(u.shape)
    return np.maximum(delta*p+sd*np.exp(-.5*u*u)/np.sqrt(2*np.pi),0)


def two_step(best,mu,cov):
    sd=np.sqrt(np.maximum(cov.diagonal(),1e-15))
    now=improvement(best-mu,sd)
    if len(mu)==1:
        return now
    slope=cov/sd[:,None]
    m=mu[None,None,:]+slope[:,None,:]*NODES[None,:,None]
    s=np.sqrt(np.maximum(sd[None,:]**2-slope**2,0))
    future=np.minimum(best,mu[:,None]+sd[:,None]*NODES)
    later=improvement(future[:,:,None]-m,s[:,None,:])
    i=np.arange(len(mu))
    later[i,:,i]=-np.inf
    return now+later.max(2)@WEIGHTS


def adaptive(ids,v):
    gaps=[]
    if ids[0]>0:
        gaps.append((2*ids[0],0,(ids[0],)))
    for a,b in zip(ids,ids[1:]):
        if b-a>1:
            gaps.append((b-a,(a+b)//2,(a,b)))
    if ids[-1]<13:
        gaps.append((2*(13-ids[-1]),13,(ids[-1],)))
    best=ids[np.argmin(v[ids])]
    return max([g for g in gaps if best in g[2]] or gaps,key=lambda g:g[0])[1]


def virtual_pairs(starts,seen):
    pairs=[]
    for a,row in zip(starts,seen):
        x=np.arange(a[0],a[-1])+.5
        pairs.append((x,np.interp(x,a,row[a])))
    return pairs


@lru_cache(maxsize=8192)
def virtual_basis(ids,mids):
    x=np.array(ids+mids)
    pool=np.setdiff1d(np.arange(N),ids)
    noise=np.r_[np.full(len(ids),1e-6),np.full(len(mids),.25)]
    cross=matern(x,pool,2)
    w=np.linalg.solve(matern(x,x,2)+np.diag(noise),cross)
    return pool,w,np.sqrt(np.maximum(1-(cross*w).sum(0),0))


def forecast(model,seen,virtual=None):
    # Input is a partial table. Unqueried entries are NaN.
    kind,l,*k=model.split('_')
    length=float(l)
    known=np.isfinite(seen)
    masks=known@(1<<np.arange(N))
    c=np.nanmean(seen,axis=1,keepdims=True)
    s=np.maximum(np.nanstd(seen,axis=1,keepdims=True),1e-8)
    z=np.where(known,(seen-c)/s,0)
    w,ds=matrices(length)
    mu=np.einsum('bi,bij->bj',z,w[masks])
    sd=ds[masks]
    best=np.nanmin(seen,axis=1,keepdims=True)
    if kind=='linear':
        for i,(mids,values) in enumerate(virtual):
            ids=np.flatnonzero(known[i])
            pool,ww,ss=virtual_basis(tuple(ids),tuple(mids))
            mu[i,pool]=np.r_[z[i,ids],(values-c[i])/s[i]]@ww
            sd[i,pool]=ss
    if kind=='ei':
        acq=-improvement((best-c)/s-mu,sd)
    elif kind=='two':
        acq=np.full_like(mu,np.inf)
        K=matern(np.arange(N),np.arange(N),length)
        for i in range(len(seen)):
            pool=np.flatnonzero(~known[i])
            cov=K[np.ix_(pool,pool)]-K[pool]@w[masks[i]][:,pool]
            acq[i,pool]=-two_step((best[i,0]-c[i,0])/s[i,0],mu[i,pool],(cov+cov.T)/2)
    else:
        acq=mu-float(k[0])*sd
    acq[known]=np.inf
    pick=(acq<=acq.min(axis=1,keepdims=True)+1e-12).argmax(axis=1)
    return pick,c+s*mu,s*sd


def simulate(model, starts, query, limit=N, trace=None):
    """Compute policy prefixes once. Every stop is scored at its first trigger."""
    n=len(starts)
    rows=np.arange(n)
    seen=np.full((n,N),np.nan)
    order=np.empty((n,limit),int)
    obs=np.empty((n,limit))
    def reveal(t,q):
        assert np.isnan(seen[rows,q]).all()
        order[:,t]=q
        seen[rows,q]=obs[:,t]=query(rows,q)
    for u in range(3):
        reveal(u,starts[:,u])
    virt=virtual_pairs(starts,seen) if model.startswith('linear') else None
    # margin = most conservative beta that still allows stopping at this prefix.
    margin=np.full((2,n,limit-3),np.nan)
    for t in range(3,limit):
        unknown=np.isnan(seen)
        if model=='high':
            q=N-1-unknown[:,::-1].argmax(1)
        elif model=='ascending':
            last=N-1-(~unknown[:,::-1]).argmax(1)
            q=np.where(last<N-1,last+1,unknown.argmax(1))
        elif model=='adaptive':
            q=np.array([adaptive(np.flatnonzero(~m),v) for m,v in zip(unknown,seen)])
        else:
            q,mu,sd=forecast(model,seen,virt)
            for a,eps in enumerate([0,.05]):
                b=np.nanmin(seen,axis=1)[:,None]/(1+eps)
                margin[a,:,t-3]=np.min(np.where(unknown,(mu-b)/np.maximum(sd,1e-14),np.inf),axis=1)
            if trace is not None:
                trace(t,seen.copy(),q.copy(),mu,sd)
        reveal(t,q)
    return order,obs,margin
