"""Plot the fixed-history GPR sensitivity trial after running compare.py."""
from compare import OUT, SD, P, GRID, BASIS, GP, FULL, CLASSIC, CONDITIONS, load, search, bracket
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

INK, MUTED, GREY, TEAL, ORANGE = '#132F44', '#455F71', '#DCE5EB', '#007C76', '#BA491C'
BLUE = '#3C65AC'
plt.rcParams.update({'font.size':11,'text.color':INK,'axes.labelcolor':MUTED,
    'xtick.color':MUTED,'ytick.color':MUTED,'axes.edgecolor':GREY,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'xtick.major.size':0,'ytick.major.size':0,'xtick.major.pad':8,'ytick.major.pad':6,
    'axes.axisbelow':True, 'svg.fonttype':'none', 'font.family':'DejaVu Sans'})


def read(name):
    with (OUT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def save(fig,name):
    for ext in ('png','svg'):
        fig.savefig(OUT/(name+'.'+ext),dpi=165,facecolor='white')
    plt.close(fig)


def setup(ax,title,detail):
    ax.grid(axis='y',color=GREY,linewidth=.85)
    ax.text(0,1.16,title,transform=ax.transAxes,fontsize=14,weight='bold')
    ax.text(0,1.068,detail,transform=ax.transAxes,fontsize=10.5,color=MUTED)


def curves():
    data=load()
    y=data[0]
    path,_,_=search(CLASSIC,FULL,y.__getitem__)
    ids=np.array(sorted(path))
    local=np.array(bracket(0,path,data)[1])
    held=np.array(sorted(set(FULL)-set(path)))
    rows=read('case')
    fig,axes=plt.subplots(1,3,figsize=(15.6,6.25),gridspec_kw={'width_ratios':[1.15,1,1]})
    fig.subplots_adjust(left=.055,right=.977,top=.64,bottom=.202,wspace=.22)
    fig.text(.035,.916,'How smoothing changes the predicted minimum',fontsize=21,weight='bold')
    fig.text(.035,.85,'40 kHz   /   125 μm spot     •     Matérn 5/2, length scale 3.67 W     •     Lower scores are better',color=MUTED,fontsize=12)
    handles=[
        Line2D([],[],lw=2.6,color=BLUE,ls='--',label='Near-interpolating GP'),
        Line2D([],[],lw=2.8,color=TEAL,label='Smoothed GP  (assumed SD 5 nm)'),
        Line2D([],[],ls='',marker='o',ms=8,mec='white',mfc=INK,label='Measured for training'),
        Line2D([],[],ls='',marker='o',ms=8,mec=ORANGE,mew=1.8,mfc='white',label='Held out'),
        Line2D([],[],ls='',marker='D',ms=7,mec='white',mfc=MUTED,label='Model minimum')]
    fig.legend(handles=handles,loc='center left',bbox_to_anchor=(.028,.79),frameon=False,
               ncol=5,handlelength=2.3,columnspacing=2.2,fontsize=11)
    for i,ax in enumerate(axes):
        name='local' if i==2 else 'full'
        train=local if i==2 else ids
        if i==0:
            setup(ax,'A   Full power sweep','9 training points and 5 held-out measurements')
            ax.set(xlim=(8.3,33.8),ylim=(13,123),xticks=[9,13,17,21,25,29,33],yticks=[20,40,60,80,100,120])
            ax.axvspan(19.8,24.1,color='#E5F3F2',zorder=0)
            ax.scatter(P[held],y[held],s=58,facecolor='white',edgecolor=ORANGE,lw=1.8,zorder=6)
            ax.set_ylabel('Surface score J (nm)',labelpad=8)
        elif i==1:
            setup(ax,'B   Same fit, magnified','Both minima fall between measured powers')
            ax.set(xlim=(19.8,24.1),ylim=(21,34),yticks=[22,24,26,28,30,32,34])
        else:
            setup(ax,'C   Refit with three points','Smoothing moves the minimum to the edge')
            ax.set(xlim=(19.8,24.1),ylim=(21,34),yticks=[22,24,26,28,30,32,34])
        if i>0:
            ax.set_xticks(P[local],[f'{p:.3f}' for p in P[local]])
        ax.set_xlabel('Laser power (W)',labelpad=8)
        ax.scatter(P[train],y[train],s=68,c=INK,edgecolors='white',lw=1.5,zorder=7)
        for s,color,ls in [(0,BLUE,'--'),(5,TEAL,'-')]:
            center,w=GP(train,y[train],s)
            show=(GRID>=P[local[0]]) & (GRID<=P[local[-1]]) if i==2 else slice(None)
            ax.plot(GRID[show],(center+w@BASIS)[show],color=color,ls=ls,lw=2.6,zorder=4)
            row=next(r for r in rows if r['fit']==name and int(r['sd_nm'])==s)
            x,m=float(row['candidate_W']),float(row['min_mean_nm'])
            if i>0:
                ax.scatter(x,m,s=80,marker='D',color=color,edgecolor='white',lw=1.1,zorder=8)
                xy={(1,0):(20.02,21.65),(1,5):(21.34,28.5),(2,0):(21.0,22.4),(2,5):(20.02,29.8)}[i,s]
                ax.annotate(f'{x:.3f} W',(x,m),xy,fontsize=11,weight='bold',color=color,
                            arrowprops=dict(arrowstyle='-',color=color,lw=1.2,shrinkB=6),zorder=9)
    fig.text(.035,.043,'Both models use the same training points in each panel. Panel B enlarges the shaded region in A. There are no measurements between 20.135 W and 21.970 W.',fontsize=11,color=MUTED)
    save(fig,'curves')


def checks():
    rows=read('replay')
    by=read('per_condition')
    fig,axes=plt.subplots(1,2,figsize=(13.6,5.7),gridspec_kw={'width_ratios':[1,1.2]})
    fig.subplots_adjust(left=.07,right=.965,top=.68,bottom=.25,wspace=.42)
    fig.text(.036,.905,'Can one more trial recover the best measured power?',fontsize=19,weight='bold')
    fig.text(.036,.828,'The same 310,464 search histories, with the next test chosen from six reserved powers. Each history retains its best measurement.',color=MUTED,fontsize=11)
    ax=axes[0]
    setup(ax,'A   All six conditions','Exact hits after one additional test')
    y=np.array([float(r['hit_pct']) for r in rows])
    ax.plot(SD,y,marker='o',lw=2.4,ms=8,c=TEAL,mec='white',mew=1.3)
    ax.set(xticks=SD,xlim=(-.55,10.9),ylim=(85.9,89.95),yticks=[86,87,88,89])
    ax.set_xlabel('Assumed score noise SD (nm)',labelpad=8)
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    for x,m,off in zip(SD,y,[(0,11),(5,-17),(-6,14),(0,10),(0,10)]):
        ax.annotate(f'{m:.2f}%',(x,m),off,textcoords='offset points',ha='center',color=TEAL,weight='bold',fontsize=10)
    ax=axes[1]
    setup(ax,'B   Change by condition','Assumed SD of 5 nm compared with near-interpolation')
    diff=[]
    for f,d in CONDITIONS:
        rates={int(r['sd_nm']):float(r['hit_pct']) for r in by if int(r['frequency_kHz'])==f and int(r['spot_um'])==d}
        diff.append(rates[5]-rates[0])
    ax.axvline(0,lw=1,c=MUTED)
    idx=np.arange(len(diff))[::-1]
    ax.barh(idx,diff,height=.49,color=[TEAL if k>=0 else ORANGE for k in diff],zorder=3)
    ax.set(yticks=idx,yticklabels=[f'{f} kHz  /  {d} μm' for f,d in CONDITIONS],
           xticks=[0,2,4,6,8,10],xlim=(-1.7,12.4),ylim=(-.55,5.55))
    ax.set_xlabel('Change in hit rate (percentage points)',labelpad=8)
    for j,k in zip(idx,diff):
        ax.text(k+(.19 if k>=0 else -.15),j, f'{k:+.2f}' if k else '0.00',va='center',
                ha='left' if k>=0 else 'right',weight='bold',color=TEAL if k>0 else ORANGE if k<0 else MUTED,fontsize=10)
    fig.text(.036,.062,'Each condition contributes 51,744 overlapping replays. All replays reuse the same 84 processed areas. The continuous minima have no direct measurements.',color=MUTED,fontsize=10.5)
    save(fig,'checks')


if __name__=='__main__':
    curves()
    checks()
