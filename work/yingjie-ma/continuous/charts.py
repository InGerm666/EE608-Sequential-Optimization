"""Figures for the discrete search, continuous proposal and proxy validation."""
import os
import numpy as np
from pipeline import (P, LENGTH, OUT, CLASSIC, FULL, CONDITIONS, fit,
                      predict, load, save, search)
from model import read
os.environ.setdefault('MPLCONFIGDIR',str(OUT.parent/'stopping'/'mpl'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ink,muted,teal,red,blue='#142E43','#486377','#00786F','#BD431A','#3968AE'
grid='#DCE7E9'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11.5,'text.color':ink,
  'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
  'xtick.major.size':0,'ytick.major.size':0,'svg.fonttype':'none',
  **{'axes.spines.'+edge:False for edge in ('left','right','top','bottom')}})


def frame(title,tag):
    f=plt.figure(figsize=(13.6,7.1),facecolor='white')
    f.text(.056,.931,'EE 608    /    CONTINUOUS POWER SELECTION        •        '+tag,
           fontsize=10.5,color=teal,weight='bold')
    f.text(.055,.843,title,fontsize=21,weight='bold')
    return f


def export(fig,stem):
    for ext in ('png','svg'):
        fig.savefig(OUT/f'{stem}.{ext}',dpi=155,facecolor='white')
    plt.close(fig)


def curve():
    y=load()[0]
    ids,t,_=search(CLASSIC,FULL,y.__getitem__)
    assert t==9
    rows=read(OUT/'classic_continuous.csv')
    full,local=[r for r in rows if float(r['length_W'])==LENGTH]
    points=[(float(row['candidate_W']),float(row['predicted_nm'])) for row in (full,local)]
    models=[fit({int(np.flatnonzero(P==float(p))[0]):y[np.flatnonzero(P==float(p))[0]]
                 for p in r['observed_W'].split()}) for r in (full,local)]
    f=frame('Nine trials suggest a new power between two measurements','40 kHz, 125 µm')
    handles=[Line2D([],[],marker='o',ls='',color=ink,ms=8,label='Measured'),
             Line2D([],[],color=teal,lw=2.7,label='GP mean, all nine'),
             Patch(color='#D4EBE8',label='Mean ± 2 model SD'),
             Line2D([],[],color=blue,lw=2.3,ls='--',label='GP mean, three neighbors'),
             Line2D([],[],marker='D',color=red,ls='',ms=8,label='Proposed power')]
    f.legend(handles=handles,loc='center',bbox_to_anchor=(.5,.763),ncol=5,columnspacing=1.5,
             frameon=False,fontsize=11)
    lines=[]
    for i in (0,1):
        ax=f.add_axes([.07+i*.478,.226,.404,.405])
        title=['A    Search across the full power range','B    Refine near the lowest measurement'][i]
        ax.set_title(title,loc='left',fontweight='bold',fontsize=13.6,pad=16)
        ax.grid(axis='y',lw=.8,color=grid)
        ax.set_axisbelow(True)
        x=np.linspace(20.135,23.805,551) if i else np.linspace(P[0],P[-1],1301)
        m,s=predict(models[0],x)
        ax.fill_between(x,m-2*s,m+2*s,color='#D4EBE8',alpha=.93)
        ax.plot(x,m,color=teal,lw=2.7)
        if i:
            a,_=predict(models[1],x)
            ax.set_xlim(19.87,24.07)
            ax.set_ylim(17,34)
            ax.set_xticks(P[6:9],[f'{p:.3f}' for p in P[6:9]])
            ax.set_yticks([18,21,24,27,30,33])
            ax.plot(x,a,color=blue,ls='--',lw=1.9)
            ax.scatter(*points[1],marker='D',s=50,color=blue,edgecolors='white',zorder=4)
            ax.annotate('Three-point fit\n21.358 W',xy=points[1],xytext=(20.95,30.1),
                        ha='center',weight='bold',color=blue,
                        arrowprops=dict(arrowstyle='-',color=blue,shrinkB=6))
            ax.vlines(points[0][0],17,points[0][1],color=red,ls=':',lw=1.3)
            ax.annotate('20.916 W\n22.67 nm',xy=points[0],xytext=(22.11,18.6),color=red,
                        weight='bold',arrowprops=dict(arrowstyle='-',color=red,shrinkB=7))
        else:
            a=np.full_like(x,np.nan)
            ax.set_xlim(8.8,33.6)
            ax.set_ylim(-8,140)
            ax.set_xticks([10,15,20,25,30])
            ax.set_yticks([0,30,60,90,120])
            ax.axvspan(P[6],P[8],color=teal,alpha=.07)
            ax.annotate('Best measured\n21.970 W, 25.04 nm',xy=(P[7],y[7]),
                        xytext=(20.1,108),ha='center',color=ink,weight='bold',
                        arrowprops=dict(arrowstyle='-',color=ink,shrinkB=7))
        ax.scatter(P[list(ids)],y[list(ids)],s=62,c=ink,edgecolor='white',lw=1.1,zorder=4)
        ax.scatter(*points[0],marker='D',color=red,s=76,edgecolor='white',lw=1.2,zorder=5)
        ax.set_xlabel('Laser power (W)',labelpad=7)
        ax.set_ylabel('Surface score J (nm)',labelpad=6)
        for p,v,sd,val in zip(x,m,s,a):
            lines.append(dict(panel=i+1,power_W=p,mean_nm=v,model_sd_nm=sd,
                              local_mean_nm=val if i else ''))
    f.text(.056,.098,'Trial 7 measured the lowest grid score. The search stopped at trial 9. The two fitted curves use only measurements available then.',
           fontsize=11,color=ink)
    f.text(.056,.046,'Both diamonds mark untested powers. The shaded region shows model uncertainty with no verified coverage guarantee.',fontsize=10.8,color=muted)
    save('figure_curve',lines)
    export(f,'continuous_fit')


def comparison():
    f=frame('Does following the continuous minimum improve the search?','RESERVED POWER CHECK')
    f.text(.056,.77,'Each method starts from the same observed powers and pays for the same number of additional measurements.',fontsize=12,color=muted)
    rows=read(OUT/'two_checks.csv')
    table=[]
    for i,group in enumerate(['all','reserved_best']):
        ax=f.add_axes([.074+i*.474,.262,.395,.345])
        ax.set_title(['All 310,464 replays','129,360 with the best power held out'][i],
                     fontsize=13.6,pad=14,loc='left',weight='bold')
        for j,anchor in enumerate(('continuous','neighbor_low')):
            sub=[r for r in rows if r['group']==group and r['anchor']==anchor]
            n=sum(int(r['n']) for r in sub)
            hits=[sum(int(r[f'hits{b}']) for r in sub) for b in (0,1,2)]
            rate=np.array(hits)*100/n
            pos=np.arange(3)+(j-.5)*.38
            ax.bar(pos,rate,color=[teal,blue][j],width=.355)
            for k,(h,r,x) in enumerate(zip(hits,rate,pos)):
                table.append(dict(group=group,anchor=anchor,extra_checks=k,n=n,hits=h,exact_pct=r))
                ax.text(x,r+2,f'{r:.1f}%',color=[teal,blue][j],fontsize=10.8,weight='bold',ha='center')
        ax.set_ylim(0,112)
        ax.set_yticks([0,25,50,75,100])
        ax.grid(axis='y',lw=.8,color=grid)
        ax.set_axisbelow(True)
        ax.set_ylabel('Exact grid hit rate (%)')
        ax.set_xticks(range(3),['Before','One check','Two checks'])
        ax.tick_params(axis='x',pad=9)
    f.legend(handles=[Patch(color=teal,label='Nearest to GP minimum'),Patch(color=blue,label='Nearest to best measurement')],
             loc='center',bbox_to_anchor=(.5,.707),ncol=2,frameon=False)
    f.text(.055,.147,'Checking near the best measurement produced more grid hits. With one check, the GP proposal was 2.08 W from the test on average.',fontsize=11.2)
    f.text(.055,.088,'We kept eight grid powers available and reserved six interior powers. Both endpoints were always available. Ties go to the lower power.',fontsize=10.6,color=muted)
    f.text(.055,.037,'These overlapping replays measure recovery of a known grid optimum. They cannot validate an unmeasured continuous optimum.',fontsize=10.6,color=muted)
    save('figure_checks',table)
    export(f,'heldout_comparison')


def costs():
    f=frame('How many trials recover the best measured power?','ALL SIX CONDITIONS')
    f.text(.056,.769,'Default GP-LCB    /    364 starts per condition    /    Total trials include the initial three measurements.',fontsize=12,color=muted)
    rows=[r for r in read(OUT/'budgets.csv') if r['subset']=='all']
    for i in range(2):
        ax=f.add_axes([.075+i*.475,.245,.398,.395])
        ax.set_title(['Exact grid minimum','Within 5% of the grid minimum'][i],fontsize=13.6,pad=14,loc='left',weight='bold')
        rates=[]
        for f0,d in CONDITIONS:
            sub=[r for r in rows if (int(r['frequency_kHz']),int(r['spot_um']))==(f0,d)]
            rates.append([float(r[['exact_pct','near_pct'][i]]) for r in sub])
        rates=np.array(rates)
        x=np.arange(3,15)
        threshold=(rates.min(0)>=90).argmax()
        ax.fill_between(x,rates.min(0),rates.max(0),color='#D4EBE8')
        ax.plot(x,rates.mean(0),color=blue,marker='.',lw=2)
        ax.plot(x,rates.min(0),color=teal,marker='.',lw=2.3)
        ax.axhline(90,color=red,ls='--',lw=1.3)
        ax.scatter(x[threshold],rates.min(0)[threshold],c=teal,s=65,zorder=4)
        ax.annotate(f'{x[threshold]} trials',xy=(x[threshold],rates.min(0)[threshold]),
                    xytext=(x[threshold]+.45,60),color=teal,weight='bold',fontsize=13,
                    arrowprops=dict(arrowstyle='-',lw=1.25,color=teal,shrinkB=6))
        ax.grid(axis='y',color=grid,lw=.8)
        ax.set_axisbelow(True)
        ax.set_ylim(0,105)
        ax.set_yticks([0,20,40,60,80,100])
        ax.set_xticks(x)
        ax.set_xlabel('Total trials',labelpad=8)
        ax.set_ylabel('Successful starts (%)')
    f.legend(handles=[Line2D([],[],color=teal,lw=2.4,label='Lowest condition'),Line2D([],[],color=blue,lw=2,label='Mean'),
            Patch(color='#D4EBE8',label='Range across six conditions'),Line2D([],[],lw=1.6,ls='--',color=red,label='90% target')],
            loc='center',bbox_to_anchor=(.505,.11),ncol=4,frameon=False)
    f.text(.056,.035,'The marked budgets are the first to cross 90% in all six known sweeps. They are retrospective benchmarks for this fixed search policy.',color=muted,fontsize=10.8)
    export(f,'trial_budget')


def local_chart():
    f=frame('Can one extra trial recover the hidden minimum?', 'THREE-POINT REFINEMENT')
    f.text(.056,.77,'The power with the lowest score was hidden between two measured neighbors. Each method tests one reserved power.',
           color=muted,fontsize=11.7)
    d=read(OUT/'same_interval_conditions.csv')
    entries=[('local','Three-point GP'),('global_in_bracket','Full-history GP'),
             ('quadratic','Convex quadratic'),('neighbor_low','Nearest, tie lower'),('neighbor_high','Nearest, tie higher')]
    table=[]
    for j,(spot,name) in enumerate([(125,'40 kHz, 125 µm'),(140,'40 kHz, 140 µm'),(0,'Both conditions')]):
        ax=f.add_axes([.20+.266*j,.269,.223,.345])
        ax.set_axisbelow(True)
        ax.set_xlim(0,108)
        ax.set_ylim(-.6,4.6)
        ax.set_xticks([0,25,50,75,100])
        ax.set_yticks(range(5),[v for _,v in entries][::-1] if j==0 else ['']*5)
        ax.tick_params(axis='y',pad=12)
        ax.grid(axis='x',color=grid,lw=.8)
        ax.set_xlabel('Exact hit rate (%)',labelpad=7)
        for i,(arm,label) in enumerate(entries):
            sub=[r for r in d if r['subset']=='inside_reserved_best' and r['arm']==arm
                 and (not spot or int(r['spot_um'])==spot)]
            n=sum(int(r['n']) for r in sub)
            hits=sum(int(r['hits']) for r in sub)
            pct=100*hits/n
            table.append(dict(panel=name,method=label,n=n,hits=hits,exact_pct=pct))
            ax.barh(4-i,pct,color=teal if i==0 else (blue if i==2 else '#A8BDCA'),height=.57)
            ax.text(pct+1.3,4-i,f'{pct:.1f}',va='center',color=ink,weight='bold',fontsize=10.7)
        ax.set_title(f'{name}\n{n:,} replays',fontsize=12.5,fontweight='bold',loc='left',pad=12)
    f.text(.056,.123,'The three-point GP leads overall. The quadratic leads at 140 µm. Both GPs must stay inside the same measured interval.',fontsize=11.1)
    f.text(.056,.061,'Only two of the six conditions contribute to this diagnostic. These overlapping starts measure recovery of a held-out grid point.',fontsize=10.8,color=muted)
    save('figure_local',table)
    export(f,'local_comparison')


if __name__=='__main__':
    local_chart()
    curve()
    comparison()
    costs()
