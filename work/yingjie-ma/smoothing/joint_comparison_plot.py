"""After joint_compare.py, draw fixed-budget curves and the common suffix of trials."""
from joint_compare import REPORT, read, P, np, X, label
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter

ink,muted,blue,teal,gris='#132F44','#4F6577','#335CAC','#00786D','#DBE6EC'
fig=plt.figure(figsize=(13,5.8))
def text(x,y,t,size=11,c=ink,bold=False):
    fig.text(x,y,t,va='center',fontsize=size,color=c,weight='bold' if bold else 'normal')
text(.035,.924,'How the next six choices changed the trial budget',20,ink,True)
text(.035,.848,'Same 364 starts at 40 kHz    /    Same GP recommendation rule    /    42 power and frequency pairs on one steel plate',11.5,muted)
text(.065,.742,'A   Exact recommendations by trial budget',13,ink,True)
text(.555,.742,'B   The six follow-up trials in every start',13,ink,True)
ax=fig.add_axes([.065,.265,.415,.41])
ax.spines[:].set_visible(False)
ax.set_axisbelow(True)
ax.set(xlim=(2.6,27.4),ylim=(-3,111),xticks=[3,6,9,13,17,21,25],yticks=[0,25,50,75,90,100])
ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
ax.tick_params(colors=muted,length=0,pad=5)
ax.set_xlabel('Total trials including the initial three',labelpad=7,color=muted)
ax.grid(axis='y',lw=.8,color=gris)
ax.axhline(90,color=muted,ls='--',lw=.85)
for method,color in [('edges-nearest',teal),('LCB-2',blue)]:
    rows=[r for r in read(REPORT/'budgets.csv') if r['opening']=='40k' and r['method']==method]
    x=np.array([int(r['total']) for r in rows]);y=np.array([float(r['exact_pct']) for r in rows])
    ax.plot(x,y,marker='o',ms=4.8,mec='white',mew=.75,lw=2.4,color=color)
    i=np.flatnonzero(y>=90)[0]
    ax.scatter(x[i],y[i],s=78,color='white',edgecolor=color,lw=2.2,zorder=5)
ax.text(10.3,73,'Edges, then neighbors',color=teal,size=10.8,weight='bold')
ax.text(10.3,62,'9 trials    99.2%',color=teal,size=11.5,weight='bold')
ax.text(19.6,26,'GP-LCB',color=blue,size=10.8,weight='bold')
ax.text(19.6,15,'25 trials    92.0%',color=blue,size=11.3,weight='bold')
stage=next(r for r in read(REPORT/'query_diversity.csv') if r['policy']=='edges-nearest' and r['total']=='9')
assert int(stage['most_common_count'])==364
lookup={label(i):i for i in range(len(X))}
order=[lookup[l] for l in stage['most_common_queries'].split(' | ')]
assert order==[14,27,28,41,40,26]
ax=fig.add_axes([.603,.347,.359,.266])
ax.set_xlim(-.5,13.5);ax.set_ylim(-.5,2.5);ax.spines[:].set_visible(False)
ax.set_xticks([0,3,6,9,12,13],[f'{P[i]:.3f}' for i in [0,3,6,9,12,13]],rotation=32,ha='right')
ax.set_yticks(range(3),['40 kHz','60 kHz','80 kHz'])
ax.tick_params(colors=muted,labelsize=9.5,length=0,pad=6)
for i in range(len(X)):
    x,y=i%14,i//14
    fc=teal if i in order else '#EAF0F4' if y else '#D3E0E8'
    ax.add_patch(Rectangle((x-.48,y-.45),.96,.9,fc=fc))
    if i in order:
        ax.text(x,y,str(4+order.index(i)),color='white',weight='bold',ha='center',va='center',size=12)
ax.text(6.5,0,'Three initial powers vary by start',ha='center',va='center',color=ink,size=10)
text(.555,.664,'Numbers mark the order of new measurements.',10.8,muted)
text(.734,.208,'Power (W)',10.3,muted)
text(.035,.097,'Trial 8 reached the runner-up at 80 kHz. Trial 9 reached the best measured pair at the same power, 31.145 W, and 60 kHz.',11,ink,True)
text(.035,.040,'This retrospective comparison reuses the same 42 scores. The winner lies one power step from the upper boundary.',10.6,muted)
for ext in ('png','svg'):
    fig.savefig(REPORT/f'comparison.{ext}',facecolor='white',dpi=165)
