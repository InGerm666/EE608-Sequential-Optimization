"""English figures for internal review. All charts use computed tables."""
import os
from model import OUT, CONDITIONS, DEFAULT, P, load, read, save, simulate
os.environ.setdefault("MPLCONFIGDIR",str(OUT/"mpl"))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
import numpy as np

ink='#132F46'
muted='#4E6576'
teal='#00786F'
blue='#26659E'
red='#BF471D'
grid='#DBE5E9'
pale='#F3F7F8'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':muted,
                    'xtick.color':muted,'ytick.color':muted,'font.size':11,
                    'axes.spines.top':False,'axes.spines.right':False,
                    'axes.spines.left':False,'axes.spines.bottom':False,
                    'xtick.major.size':0,'ytick.major.size':0,'svg.fonttype':'none'})


def canvas(heading,sub,number,height):
    f=plt.figure(figsize=(14,height),facecolor='white')
    f.text(.053,.945,f'EE 608     /     SEQUENTIAL OPTIMIZATION       {number}     •     EXPLORATORY',fontsize=10,weight='bold',color=teal)
    f.text(.053,.861,heading,fontsize=22,weight='bold')
    f.text(.053,.80,sub,fontsize=12,color=muted)
    return f


def export(f,stem):
    for ext in ('png','svg'):
        f.savefig(OUT/f'{stem}.{ext}',dpi=165,facecolor='white')
    plt.close(f)


def failure():
    y=load()[0]
    steps=[r for r in read(OUT/'example_steps.csv') if r['method']=='guard'
           and r['start_W'].startswith('29.310')]
    first=steps[0]
    hist=list(map(float,first['start_W'].split()))
    hist.extend(float(r['next_W']) for r in steps if r['next_W'])
    f=canvas('The best power appears two trials before the stop',
             '40 kHz, 125 µm   /   The first three trials use the highest powers. Only measured scores appear below.','01',6.6)
    rows=[]
    for i,(t,title,detail) in enumerate([(3,'The original rule stops','The revised rule requires a fourth trial.'),
                               (7,'The search reaches 21.970 W','The search still needs two lower powers.'),
                               (9,'Two lower powers confirm the stop','Both score worse. Return 21.970 W.')]):
        ax=f.add_axes([.066+i*.319,.278,.266,.366])
        ax.set_title(f'Trial {t}',loc='left',fontsize=14,weight='bold',pad=23,color=red if i==0 else teal)
        ax.set_xlim(8,34.7)
        ax.set_ylim(0,134)
        ax.set_yticks([0,30,60,90,120])
        ax.set_xticks([10,15,20,25,30])
        if i==0:
            ax.set_ylabel('Surface score J (nm)',labelpad=7)
        ax.set_xlabel('Power (W)',labelpad=5)
        ax.grid(axis='y',color=grid,linewidth=.8)
        ax.set_axisbelow(True)
        ids=np.array([np.flatnonzero(P==v)[0] for v in hist[:t]])
        j=ids[y[ids].argmin()]
        for n,k in enumerate(ids,1):
            rows.append(dict(panel_total=t,trial=n,power_W=P[k],J_nm=y[k],best_so_far=int(k==j)))
        if i:
            ax.plot(P[ids[3:]],y[ids[3:]],lw=1.8,color=teal)
        ax.scatter(P[ids[:3]],y[ids[:3]],s=58,c=ink,zorder=3)
        ax.scatter(P[ids[3:]],y[ids[3:]],s=58,c=teal,zorder=3)
        color=red if i==0 else teal
        ax.scatter([P[j]],[y[j]],s=184,facecolors='none',edgecolors=color,linewidth=2,zorder=4)
        xy=(15,80) if i==0 else ((18.3,89) if i==2 else (10,49))
        ax.annotate(f'{P[j]:.3f} W\n{y[j]:.2f} nm',xy=(P[j],y[j]),xytext=xy,
                    fontsize=11,fontweight='bold',color=color,
                    arrowprops=dict(arrowstyle='-',color=color,lw=1.3,shrinkB=9))
        ax.text(0,-.355,title,fontsize=11.5,weight='bold',transform=ax.transAxes)
        ax.text(0,-.457,detail,fontsize=10,color=muted,transform=ax.transAxes)
    f.text(.053,.032,'After replay, the full sweep confirms 21.970 W. The original recommendation at 32.980 W scored 353.28% above the minimum.',fontsize=10.6,color=muted)
    save('figure_01.csv',rows)
    export(f,'01_stop')


def heatmap():
    f=canvas('A 90% average can hide a 44% hit rate',
             'Exact hits across 364 starts per condition. Each row uses five conditions to set a rule for the sixth.','02',7.1)
    rows=read(OUT/'folds.csv')
    labels=[('gp_fixed','GP, fixed budget'),('gp_stop','GP, adaptive stop'),('default_fixed','Default GP, fixed budget'),
            ('default_stop','Default GP, adaptive stop'),('interpolated_stop','GP with interpolation'),('simple_stop','Simple search, adaptive stop')]
    ax=f.add_axes([.251,.214,.721,.475])
    ax.set_xlim(-.5,7.55)
    ax.set_ylim(5.5,-.5)
    ax.axis('off')
    points=[]
    for j,(freq,spot) in enumerate(CONDITIONS):
        ax.text(j,-.66,f'{freq} kHz\n{spot} µm',ha='center',va='bottom',fontsize=10.5,color=muted)
    for j,lab in [(6,'All\nstarts'),(7,'Mean\ntrials')]:
        ax.text(j,-.66,lab,ha='center',va='bottom',fontsize=10.5,weight='bold')
    for i,(family,name) in enumerate(labels):
        ax.text(-.68,i,name,ha='right',va='center',fontsize=11,weight='bold' if i==1 else 'normal')
        d={(int(r['frequency_kHz']),int(r['spot_um'])):r for r in rows if
                  r['family']==family and r['tolerance_pct']=='0'}
        rates=[float(d[c]['success_pct']) for c in CONDITIONS]
        cost=np.mean([float(d[c]['mean_total']) for c in CONDITIONS])
        points.extend(d.values())
        for j,x in enumerate(rates+[np.mean(rates),cost]):
            fail=x<90 and j<7
            fg=red if fail else (teal if j<6 else ink)
            bg=('#FBE0D3' if x>=60 else '#F8C6AC') if fail else ('#DEF1EE' if j<6 else pale)
            ax.add_patch(plt.Rectangle((j-.48,i-.462),.96,.924,color=bg,ec='none'))
            ax.text(j,i,(f'{x:.1f}%' if j<7 else f'{x:.2f}'),ha='center',va='center',
                    color=fg,weight='bold' if fail or j>=6 else 'normal',fontsize=11.8)
    f.text(.053,.133,'Orange cells fall below the 90% target. Each total includes the three starting powers.',color=red,fontsize=11.4)
    f.text(.053,.066,'Default GP uses length 2 and exploration weight 2. The first two rows also tune the query model. All sweeps share one plate.',fontsize=10.8,color=muted)
    save('figure_02.csv',points)
    export(f,'02_holdout')


def noise():
    f=canvas('How many trials does an exact recommendation cost?',
             'Simulated field noise. Repeat policies target 95% during training. The dashed line marks the 90% test target.','03',7.1)
    d=[]
    for sd in (.5,1,2):
        for file,kind in [('confirm','No repeats'),('retest','Batch repeats'),('confirm','Sequential, top 2')]:
            threshold=0 if kind=='No repeats' else 95
            r,=[r for r in read(OUT/f'{file}_overview.csv') if float(r['sd_nm'])==sd and int(r['training_threshold'])==threshold]
            d.append(dict(sd_nm=sd,method=kind,cost=float(r['mean_total']),worst=float(r['worst_pct']),feasible=int(r['feasible_folds'])))
    r,=[r for r in read(OUT/'shortlist_overview.csv') if r['k']=='3' and r['training_threshold']=='95']
    d.append(dict(sd_nm=2,method='Sequential, top 3',cost=float(r['mean_total']),worst=float(r['worst_pct']),feasible=int(r['feasible_folds'])))
    colors={'No repeats':muted,'Batch repeats':blue,'Sequential, top 2':teal,'Sequential, top 3':'#8154AA'}
    xs=[0,1,2,3.5,4.5,5.5,7,8,9,10]
    for i,field in enumerate(['cost','worst']):
        ax=f.add_axes([.082+i*.484,.275,.404,.38])
        ax.set_title(['Mean total trials','Lowest exact hit rate across conditions'][i],loc='left',fontsize=13,weight='bold',pad=18)
        ax.set_xlim(-.7,10.8)
        ax.grid(axis='y',color=grid)
        ax.set_axisbelow(True)
        ax.set_xticks([1,4.5,8.5],['0.5 nm','1 nm','2 nm'])
        ax.tick_params(axis='x',pad=11)
        ax.set_xlabel('Assumed noise SD',labelpad=8)
        ax.set_ylim((0,135) if not i else (49,105))
        if i:
            ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
            ax.axhline(90,color=red,lw=1.5,ls='--')
        for x,r in zip(xs,d):
            val=r[field]
            color=colors[r['method']]
            if i:
                ax.scatter(x,val,c=color,s=70,zorder=3)
            else:
                ax.bar(x,val,color=color,width=.72)
            offset=3 if not i else (2.2 if val>88 else -4.9)
            ax.text(x,val+offset,f'{val:.1f}',fontsize=10,color=color,ha='center',weight='bold')
    handles=[Line2D([0],[0],lw=0,marker='s',color=c,markersize=9,label=l) for l,c in colors.items()]
    f.legend(handles=handles,loc='center',bbox_to_anchor=(.51,.735),ncol=4,frameon=False,fontsize=11)
    f.text(.053,.121,'At 2 nm, the top-two search missed its training constraint in every fold. We show its fallback. The top-three test was added afterwards.',fontsize=10.5,color=muted)
    f.text(.053,.061,'6 conditions × 364 starts × 100 simulated replicates. The repeat strategies use separate noise draws. Each repeat costs one trial.',fontsize=10.5,color=muted)
    save('figure_03.csv',d)
    export(f,'03_repeats')


def classic():
    from search import apply_rule
    y=load()[0]
    details={}
    def snapshot(t,history,q,mu,sd):
        h=history[0]
        details[t]=(h.copy(),int(q[0]),mu[0].copy(),sd[0].copy())
    sim=simulate(DEFAULT,np.array([[1,2,3]]),lambda r,i:y[i],trace=snapshot)
    end=int(apply_rule(DEFAULT+':bound:3:2',0,sim)[0])
    assert end==9 and P[sim[0][0,6]]==21.97
    rows=[]
    for t,(h,q,mu,sd) in details.items():
        if t>end:
            break
        for j in np.where(np.isnan(h))[0]:
            rows.append(dict(total=t,best_measured_nm=np.nanmin(h),power_W=P[j],
                 mean_nm=mu[j],sd_nm=sd[j],lower_nm=mu[j]-2*sd[j],
                 lowest_bound=int(j==q),query_now=int(j==q and t<end),stop=int(t==end)))
    save('figure_04.csv',rows)
    f=canvas('Why run two more trials after finding 21.970 W?',
             '40 kHz, 125 µm    /    GP-LCB with length 2 and exploration weight 2. Lower scores are better.','04',7.65)
    labels=[Line2D([0],[0],marker='o',markersize=7,color=ink,lw=0,label='Measured score'),
            Line2D([0],[0],marker='.',color=blue,lw=1.8,label='GP mean'),
            Line2D([0],[0],marker='.',color=teal,lw=1.8,label='Lower bound (mean − 2 SD)'),
            Line2D([0],[0],ls='--',lw=1.5,color=red,label='Best measured score')]
    f.legend(handles=labels,ncol=4,loc='center',bbox_to_anchor=(.5,.74),frameon=False,fontsize=11)
    for i,t in enumerate((3,7,9)):
        ax=f.add_axes([.068+i*.315,.292,.26,.31])
        h,q,mu,sd=details[t]
        seen=np.isfinite(h)
        best=np.nanmin(h)
        lcb=mu-2*sd
        assert np.isclose(lcb[q],lcb[~seen].min())
        m=np.where(seen,h,mu)
        low=np.where(seen,h,lcb)
        ax.set_xlim(8,34.3)
        ax.set_ylim(-6,135)
        ax.set_yticks([0,30,60,90,120])
        ax.set_xticks([10,15,20,25,30])
        ax.set_title(f'After {t} trials',loc='left',weight='bold',pad=17,fontsize=14)
        if not i:
            ax.set_ylabel('Surface score J (nm)')
        ax.set_xlabel('Power (W)')
        ax.grid(axis='y',color=grid,lw=.8)
        ax.set_axisbelow(True)
        ax.plot(P,m,color=blue,lw=1.8,marker='.',markersize=6)
        ax.plot(P,low,color=teal,lw=1.8,marker='.',markersize=6)
        ax.fill_between(P,low,m,color=teal,alpha=.065)
        ax.axhline(best,ls='--',color=red,lw=1.5)
        ax.scatter(P[seen],h[seen],c=ink,s=45,zorder=5)
        ax.scatter([P[q]],[lcb[q]],s=165,edgecolor=teal,lw=2,facecolor='none',zorder=6)
        status=f'Test {P[q]:.3f} W next' if t<end else f'Stop at {P[np.nanargmin(h)]:.3f} W'
        ax.text(0,-.39,status,weight='bold',color=teal,fontsize=13,transform=ax.transAxes)
        relation='<' if t<end else '≥'
        ax.text(0,-.54,f'{lcb[q]:.2f} nm  {relation}  {best:.2f} nm',fontsize=12,weight='bold',transform=ax.transAxes)
    f.text(.053,.074,'The ring marks the lowest bound among untested powers. Stop when it reaches the best measured score. Lines connect grid points.',fontsize=10.8,color=muted)
    f.text(.053,.028,'Only after replay can we verify the first hit at trial 7. This example uses a fixed heuristic. Its bounds have no guaranteed coverage.',fontsize=10.8,color=muted)
    export(f,'04_gp_trace')


if __name__=='__main__':
    classic()
    failure()
    heatmap()
    noise()
