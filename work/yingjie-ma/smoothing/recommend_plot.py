"""Draw the briefing figure after running recommend.py."""
import csv
from recommend import OUT, np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def read_csv(name):
    with (OUT / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def main():
    navy,grey,teal,blue,rust,grid = '#123148','#435E70','#00766C','#3B63AC','#AD481E','#DDE6EB'
    fig,axs=plt.subplots(1,3,figsize=(15.8,6.0),gridspec_kw={'width_ratios':[1,1,1.23]})
    fig.subplots_adjust(left=.048,right=.971,bottom=.26,top=.638,wspace=.32)
    fig.text(.036,.90,'What does one more polishing trial tell us?',color=navy,weight='bold',size=21)
    fig.text(.036,.835,'Six steel polishing conditions   /   14 powers per condition   /   2,184 starting triples from 84 processed areas',size=12,color=grey)
    for ax,head,sub in zip(axs,['A   Is the best power higher?', 'B   Does trial 4 help?', 'C   Which power gets recommended?'],
                          ['Best power above the initial range','Mean gap to the best unseen score (nm)','Exact match to the best of all 14 powers']):
        ax.text(0,1.25,head,weight='bold',size=13.1,color=navy,transform=ax.transAxes)
        ax.text(0,1.096,sub,size=10.9,color=grey,transform=ax.transAxes)
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=grey,length=0,pad=6,labelsize=10)
        ax.set_axisbelow(True)
        ax.grid(axis='y',color=grid,lw=.9)
    ax=axs[0]
    d=read_csv('shape_totals')
    for j,name in enumerate(('decreasing','middle_best')):
        r=next(k for k in d if k['shape']==name)
        val=100*int(r['outside_high'])/int(r['n'])
        ax.bar(j,val,width=.51,color=blue if j==0 else teal)
        ax.text(j,val+3,f'{val:.1f}%',size=13,weight='bold',color=navy,ha='center')
    ax.set(ylim=(0,72),yticks=[0,20,40,60],xlim=(-.57,1.57),xticks=(0,1),
           xticklabels=['Scores fall\n1,206 starts','Middle wins\n461 starts'])
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax=axs[1]
    held=read_csv('scan_held_out')
    pairs=np.array([[float(r['gap_nm']) for r in held if r['t']==str(i)] for i in (3,4)])
    for a,b in pairs.T:
        ax.plot([0,1],[a,b],lw=1.4,marker='o',ms=4,c='#A5BAC8')
    av=pairs.mean(1)
    ax.plot([0,1],av,marker='o',ms=8,lw=3,color=teal,zorder=5)
    for j,m in enumerate(av):
        ax.text(j+[-.08,.08][j],m,f'{m:.2f}',color=teal,weight='bold',va='center',ha=['right','left'][j],size=12.5)
    ax.set(ylim=(0,19.4),yticks=[0,5,10,15],xlim=(-.44,1.45),xticks=(0,1),
           xticklabels=['After 3 trials','After 4 trials'])
    ax.text(.50,.06,'Same 10 unseen powers',transform=ax.transAxes,ha='center',color=grey,fontsize=10)
    ax=axs[2]
    x=np.arange(3,10)
    for i,(name,color,style) in enumerate([('scan_jackknife',teal,'-'),('5',rust,'--')]):
        y=np.array([float(r['exact_pct']) for r in read_csv('sensitivity') if r['method']==name and int(r['t']) in x])
        ax.plot(x,y,lw=2.7,ls=style,marker='o' if not i else 's',ms=6,color=color,mec='white',mew=.8)
        ax.text(8.02,y[-2]+(5 if not i else -12),f'{y[-2]:.1f}%',ha='center',weight='bold',color=color,fontsize=11.5)
    ax.set(ylim=(0,111),yticks=[0,25,50,75,100],xticks=x,xlim=(2.78,9.22))
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.set_xlabel('Total trials',color=grey,labelpad=9,fontsize=11)
    ax.text(.035,.87,'Scan-based noise',transform=ax.transAxes,weight='bold',color=teal,fontsize=10)
    ax.text(.035,.772,'Fixed 5 nm noise',transform=ax.transAxes,weight='bold',color=rust,fontsize=10)
    fig.text(.037,.095,'B compares predictions on the same unmeasured powers before and after trial 4. Gray lines show the six conditions. The green line shows their mean.',size=10.7,color=grey)
    fig.text(.037,.043,'C allows recommendations of measured powers. At trial 8, the scan-based model recommended a previously tested power in 2,168 of 2,184 replays.',size=10.7,color=navy)
    for ext in ('svg','png'):
        fig.savefig(OUT/f'recommendations.{ext}',dpi=160,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    main()
