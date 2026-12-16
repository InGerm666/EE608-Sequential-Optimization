"""Plot the first five observations and a separate post-search check."""
from joint_search import main,OUT,np,P,F
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

ink='#142E43'; muted='#476177'; grey='#E8EFF3'; green='#007368'; blue='#3359AD'
rust='#AD421C'; white='#FFFFFF'
fig=plt.figure(figsize=(14.8,7.9))
grid,y=main()
assert all((r['n']==len(r['known'])) for r in grid)
start=grid[0]['known']
q4,q5=grid[0]['q'],grid[1]['q']
color=LinearSegmentedColormap.from_list('J',['#007468','#8ED6C9','#F2F5F6','#D5DEE5','#9BAEBC'])
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','pdf.fonttype':42})


def txt(x,v,t,size=12,c=ink,strong=False):
    fig.text(x,v,t,va='center',fontsize=size,color=c,weight='bold' if strong else 'normal')


def panel(bottom,check):
    ax=fig.add_axes([.115,bottom,.856,.186])
    ax.set_xlim(-.53,13.53);ax.set_ylim(-.52,2.52)
    ax.set_xticks(np.arange(14),[f'{p:.3f}' for p in P])
    ax.set_yticks(np.arange(3),[f'{f} kHz' for f in F])
    ax.tick_params(length=0,pad=6,labelsize=10.5,colors=muted)
    ax.spines[:].set_visible(False)
    for i in range(42):
        x=i%14; v=i//14
        if not check:
            face=ink if i in start else rust if i==q4 else blue if i==q5 else grey
            text=f'{y[i]:.2f}' if i in start else '4th' if i==q4 else '5th' if i==q5 else ''
            tc=white
        else:
            face=color(np.interp(y[i],[20,25,32,60,120],[0,.22,.48,.72,1]))
            tc=white if y[i]<22.65 else ink
            text=f'{y[i]:.2f}'
        ax.add_patch(Rectangle((x-.484,v-.478),.968,.956,color=face,lw=0))
        ax.text(x,v,text,ha='center',va='center',color=tc,fontsize=10.5,
                weight='bold' if (not check or i in [7,26]) else 'normal')
        if check and i in (7,26):
            ax.add_patch(Rectangle((x-.475,v-.46),.95,.92,facecolor='none',edgecolor=ink,lw=2.4))
    return ax


txt(.038,.935,'Three powers at one frequency can miss the best combination',22,ink,True)
txt(.038,.874,'Steel polishing   /   125 μm spot   /   14 powers × 3 pulse frequencies   /   Lower surface scores are better',12.5,muted)
txt(.038,.795,'A    Where the search went after three measurements',14.5,ink,True)
txt(.038,.747,'Dark cells show the initial scores in nm. The model selected trial 5 only after it observed the result of trial 4.',11.5,muted)
panel(.53,False)
txt(.115,.452,f'Trial 4    20.135 W at 60 kHz    →    {y[q4]:.2f} nm',12,rust,True)
txt(.553,.452,f'Trial 5    32.980 W at 80 kHz    →    {y[q5]:.2f} nm',12,blue,True)
txt(.038,.367,'B    All 42 measured scores, revealed after the search',14.5,ink,True)
txt(.038,.319,'The outlines mark the best power at 40 kHz and the best combination across all three frequencies.',11.5,muted)
panel(.103,True)
txt(.036,.025,'Power (W)',10.5,muted,True)
txt(.212,.026,'40 kHz only     21.970 W    /    25.04 nm',12,green,True)
txt(.57,.026,'All frequencies     31.145 W at 60 kHz    /    20.14 nm',12,ink,True)
for ext in ['png','svg','pdf']:
    fig.savefig(OUT/('joint_search.'+ext),facecolor=white,dpi=170)
