"""Plot the two retrospective starting positions from starting_points.py."""
import csv
from compare import OUT
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

with (OUT/'starting_points.csv').open() as f:
    stats = {(r['group'],r['policy']):r for r in csv.DictReader(f) if r['condition']=='all'}
navy,blue,teal,grey,grid='#132F44','#365FA6','#007A70','#496174','#DAE3E9'
fig,axes=plt.subplots(1,2,figsize=(12.6,5.3),sharey=True)
fig.subplots_adjust(left=.085,right=.97,top=.695,bottom=.262,wspace=.12)
fig.text(.046,.908,'How many more trials find the lowest measured score?',fontsize=18,weight='bold',color=navy)
fig.text(.046,.837,'Six laser polishing conditions    /    Three initial measurements    /    14 available powers per condition',fontsize=11.5,color=grey)
for ax,group,title in zip(axes,['left','covers'],['All three powers below the optimum','Initial range spans the untested optimum']):
    row=stats[group,'global']
    ax.set_title(title,fontsize=13.1,weight='bold',color=navy,loc='left',pad=12)
    ax.set(xlim=(-.1,6.15),ylim=(0,104.5),xticks=range(7),yticks=[0,25,50,75,90,100])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,labelcolor=grey,pad=6)
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.set_axisbelow(True)
    ax.grid(color=grid,axis='y',lw=.75)
    ax.axhline(90,color=grey,lw=1,ls=(0,(4,4)))
    ax.set_xlabel('Additional trials beyond the first three',color=grey,labelpad=9)
    ax.text(.025,.94,f"{int(row['n']):,} starts",transform=ax.transAxes,color=grey,fontsize=10,va='top')
    for method,colour in [('global',blue),('local',teal)]:
        if group=='left' and method=='local':
            continue
        d=stats[group,method]
        values=[float(d['pct_plus_'+str(n)]) for n in range(7)]
        ax.plot(range(7),values,color=colour,lw=2.6,marker='o',ms=6,mec='white',zorder=3)
        threshold=int(d['extra90'])
        assert values[threshold-1]<90<=values[threshold]
        ax.scatter(threshold,values[threshold],s=104,facecolor='white',edgecolor=colour,lw=2.5,zorder=4)
        label='Full range' if method=='global' else 'Initial range only'
        ax.text(.99,.17 if method=='local' else .28,
                f'{label}   +{threshold} trials   {values[threshold]:.1f}%',transform=ax.transAxes,
                color=colour, fontsize=10.4,weight='bold',va='top',ha='right',
                bbox=dict(facecolor='white',alpha=.92,linewidth=0,pad=1.8))
        ax.vlines(threshold,0,values[threshold],ls=':',lw=1.3,color=colour,alpha=.65,zorder=2)
axes[0].set_ylabel('Hit rate by trial budget',labelpad=10,color=grey)
fig.text(.048,.094,'The dashed line marks 90%. The two groups were identified after replay. Both policies use GP-LCB with assumed score noise SD of 5 nm.',fontsize=10.1,color=grey)
fig.text(.048,.041,'In 123 of 461 starts where the middle power scored best, the overall best power was outside the initial range.',fontsize=10.5,color=navy,weight='bold')
for suffix in ('png','svg'):
    fig.savefig(OUT/('starting_points.'+suffix),dpi=155,facecolor='white')
