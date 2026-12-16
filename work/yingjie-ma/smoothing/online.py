"""Sequential smoothing trial. Run .venv/bin/python -B work/yingjie-ma/smoothing/online.py.

The next experiment minimizes a lower confidence bound on unused grid powers.
The continuous minimum of the mean is a separate, unmeasured proposal.
"""
from itertools import combinations
from compare import (np, P, K, HERE, GRID, FULL, CLASSIC, CONDITIONS, load,
                     minimize, save)
from pipeline import predict, LENGTH

NOISE = 5.0  # Assumed observation SD of J in nm, not a process noise estimate.


def refit(observed, noise):
    ids = np.array(sorted(observed))
    y = np.array([observed[i] for i in ids])
    scale = max(y.std(), 1e-8)
    A = K[np.ix_(ids, ids)] + (1e-6 + (noise / scale)**2)*np.eye(len(ids))
    alpha = np.linalg.solve(A, y-y.mean())
    gp = (P[ids], y.mean(), alpha, A, scale, LENGTH)
    pool = np.array([i for i in FULL if i not in observed], dtype=int)
    mu, sd = predict(gp, P[pool])
    lcb = mu - 2*sd
    j = np.flatnonzero(lcb <= lcb.min() + 1e-12*scale)[0]
    return ids, gp, pool[j], mu[j], sd[j], lcb.min()


def path(start, reveal, noise, *, extend=False, trace=None):
    observed = {i: float(reveal(i)) for i in start}
    stop = None
    while len(observed) < len(P):
        ids, gp, next_id, mu, sd, bound = refit(observed, noise)
        best = min(observed, key=lambda i: (observed[i], i))
        done = bound >= observed[best]
        if done and stop is None:
            stop = len(observed)
        if trace is not None:
            w = np.zeros(len(P))
            w[ids] = gp[2]
            x, v = minimize(w[None, :])
            trace.append(dict(n=len(ids), observed_W=' '.join(f'{P[i]:.3f}' for i in observed),
                best_W=P[best], best_J_nm=observed[best], mean_min_W=x[0],
                mean_min_J_nm=gp[1]+v[0], lowest_LCB_nm=bound,
                next_W='' if done else P[next_id], next_mu_nm='' if done else mu,
                next_sd_nm='' if done else sd, stop=int(done)))
        if done and not extend:
            break
        assert next_id not in observed
        observed[next_id] = float(reveal(next_id))
    return tuple(observed), stop or len(observed)


def example(y):
    trace = []
    order, stop = path(CLASSIC, y.__getitem__, NOISE, trace=trace)
    # Erase every not-yet-measured score and reproduce each individual decision.
    for row in trace:
        prefix = order[:row['n']]
        redacted = {j: y[j] for j in prefix}
        _, _, j, _, _, bound = refit(redacted, NOISE)
        assert bound == row['lowest_LCB_nm']
        if row['n'] < stop:
            assert j == order[row['n']]
    assert stop == 9 and order == (1, 2, 3, 6, 8, 12, 5, 7, 9)
    save('online_trace', trace)
    return order, trace


def budgets(data):
    rows = []
    for noise in [0., NOISE]:
        first, stops = [], []
        for y in data:
            # Fixed budgets continue even after the separate heuristic stop signal.
            histories = [path(start, y.__getitem__, noise, extend=True)
                         for start in combinations(FULL, 3)]
            target = y.argmin()  # Evaluation only after the choices are frozen.
            for seq, stop in histories:
                hit = seq.index(target) + 1
                if hit > 3:
                    first.append(hit)
                    stops.append(stop)
        assert len(first) == 1716
        if noise == 0:
            assert sum(t <= 8 for t in first) == 1617
        for n in range(3,15):
            rows.append(dict(assumed_sd_nm=noise, total=n, extra=n-3,
                histories=len(first), exact=sum(t <= n for t in first),
                hit_pct=100*np.mean(np.array(first)<=n),
                mean_heuristic_stop=np.mean(stops),
                exact_pct_at_heuristic_stop=100*np.mean(np.array(first)<=np.array(stops))))
    save('online_budgets', rows)


def draw(y, order, trace):
    import sys
    sys.path.insert(0, str(HERE))  # Both scratch directories contain figures.py.
    from figures import plt, Line2D, TEAL, MUTED, INK, ORANGE, GREY, BLUE, save as savefig
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 5.5), sharey=True)
    fig.subplots_adjust(left=.066, right=.978, top=.68, bottom=.235, wspace=.105)
    fig.text(.043, .905, 'After each measurement, refit the GP using every observed power',
             size=19, weight='bold')
    fig.text(.043, .837, '40 kHz, 125 μm spot   /   Assumed score noise SD 5 nm   /   Lower surface scores are better',
             size=11.5, color=MUTED)
    key = [Line2D([], [], color=TEAL, lw=2.5, label='GP mean'),
           Line2D([], [], marker='o', color=INK, ls='', ms=8, label='Observed score'),
           Line2D([], [], marker='D', color=BLUE, ls='', ms=7, label='Predicted minimum'),
           Line2D([], [], color=ORANGE, lw=2, ls='--', label='Next power to measure')]
    fig.legend(handles=key, frameon=False, loc='center left', bbox_to_anchor=(.032,.766), ncol=4)
    for ax, n in zip(axes, (3, 4, 9)):
        row = trace[n-3]
        ids = list(order[:n])
        _, gp, _, _, _, _ = refit({j:y[j] for j in ids}, NOISE)
        xx = GRID[::8]
        m, sd = predict(gp, xx)
        ax.grid(axis='y', color=GREY)
        ax.fill_between(xx, m-sd, m+sd, color=TEAL, alpha=.10, lw=0)
        ax.plot(xx, m, color=TEAL, lw=2.4)
        ax.scatter(P[ids], y[ids], color=INK, edgecolor='white', s=58, lw=1, zorder=5)
        ax.scatter(row['mean_min_W'], row['mean_min_J_nm'], marker='D',
                   color=BLUE, edgecolor='white', lw=1, s=62, zorder=6)
        ax.set(xlim=(8.75,33.35), ylim=(-1,134), xticks=[10,15,20,25,30],
               yticks=[0,25,50,75,100,125], xlabel='Power (W)')
        ax.set_title(f'{n} measurements', loc='left', size=13, weight='bold', color=INK, pad=8)
        if not row['stop']:
            ax.axvline(row['next_W'], ymax=.84, color=ORANGE, ls='--', lw=1.7)
            action = f"Next trial   {row['next_W']:.3f} W"
        else:
            action = 'Grid search stops'
        ax.text(.04,.89,action,color=ORANGE,weight='bold',transform=ax.transAxes,fontsize=11)
        ax.text(0,-.32,f"Mean minimum   {row['mean_min_W']:.3f} W",color=BLUE,
                weight='bold',transform=ax.transAxes,fontsize=11.5)
    axes[0].set_ylabel('Surface score J (nm)')
    fig.text(.066,.032,'Shading shows one model standard deviation. The next power minimizes the lower confidence bound among unmeasured settings.',
             size=10.5, color=MUTED)
    savefig(fig,'online')


if __name__ == '__main__':
    data = load()
    order, trace = example(data[0])
    budgets(data)
    draw(data[0], order, trace)
