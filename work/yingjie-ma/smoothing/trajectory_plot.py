"""Create a full-page overview, slide, and per-trial pages from the blinded replay."""
from trajectory import np, P, OUT, X, model, export
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Patch

INK='#122F44'; MUTED='#496174'; GRID='#DEE7EC'; TEAL='#00796D'; BAND='#D9EFEB'
BLUE='#244FC0'; ORANGE='#B34713'; NEUTRAL='#8196A6'; WHITE='#FFFFFF'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,
    'xtick.color':MUTED,'ytick.color':MUTED,'xtick.major.size':0,'ytick.major.size':0,
    'xtick.major.pad':5,'ytick.major.pad':5,'axes.labelcolor':MUTED,'svg.fonttype':'none',
    'axes.spines.right':False,'axes.spines.left':False,'axes.spines.top':False,
    'axes.spines.bottom':False,'axes.axisbelow':True,'pdf.fonttype':42})


def textat(fig, x,y,s,size,c=INK,bold=False,align='left'):
    fig.text(x,y,s,fontsize=size,color=c,weight='bold' if bold else 'normal',ha=align,va='center')


def line(fig,x0,x1,y):
    fig.add_artist(Line2D([x0,x1],[y,y],lw=1,c=GRID,transform=fig.transFigure))


def key(fig,x,y,size=11):
    art=[Line2D([],[],ls='',marker='o',ms=7,color=INK,label='Measured score'),
         Line2D([],[],lw=2.5,c=TEAL,label='GP mean'),
         Patch(fc=BAND,label='Mean ± 1 model SD'),
         Line2D([],[],ls='',marker='o',ms=10,mec=BLUE,mew=2,mfc='none',label='Recommended power'),
         Line2D([],[],ls='--',lw=1.8,c=ORANGE,marker='v',ms=6,label='Next experiment')]
    fig.legend(handles=art,ncol=5,bbox_to_anchor=(x,y),loc='center left',borderaxespad=0,
               borderpad=0,frameon=False,handlelength=1.7,columnspacing=1.8,fontsize=size,
               handletextpad=.58,labelcolor=INK)


def axes(fig,rect,big=False):
    ax=fig.add_axes(rect)
    ax.set(xlim=(8.67,33.47),ylim=(0,135),xticks=[10,15,20,25,30],yticks=[0,40,80,120])
    if big:
        ax.set_xticks([10,12,14,16,18,20,22,24,26,28,30,32])
        ax.set_yticks([0,20,40,60,80,100,120])
    ax.tick_params(labelsize=13 if big else 10.5)
    ax.grid(axis='y',color=GRID,lw=.88)
    ax.vlines(P,0,2.6,color=NEUTRAL,lw=.88)
    return ax


def draw(ax,st,big=False):
    u=1.42 if big else 1.
    r,q=st['r'],st['q']
    m,d=st['mu'],st['sd']
    ax.fill_between(X,m-d,m+d,fc=BAND,zorder=1.6)
    ax.plot(X,m,c=TEAL,lw=2.2*u,zorder=2)
    if q is not None:
        ax.vlines(P[q],0,128,ls=(0,(3.6,2.8)),lw=1.6*u,color=ORANGE,zorder=3)
        ax.scatter(P[q],130,marker='v',color=ORANGE,s=51*u*u,zorder=5)
    ax.scatter(P[st['ids']],st['ys'],fc=INK,ec=WHITE,lw=1.15*u,s=56*u*u,zorder=6)
    ax.scatter(P[r],m[r*64],s=219*u*u,fc='none',ec=BLUE,lw=2.15*u,zorder=8)


def panel(fig,rect,st,compressed=False):
    x,y,w,h=rect
    n,r,q=st['n'],st['r'],st['q']
    header=y+h
    dh=.026 if not compressed else .044
    sz=11.8 if not compressed else 11
    textat(fig,x,header,f'{n} trials',sz+1.2,INK,True)
    textat(fig,x+w*.24,header,f'Pick  {P[r]:.3f} W',sz,BLUE,True)
    textat(fig,x+w,header,'Stop' if q is None else f'Next  {P[q]:.3f} W',sz,
           TEAL if q is None else ORANGE,True,'right')
    if n==3:
        latest='Start with 10.960, 12.795 and 14.630 W'
    elif n==6:
        latest='31.145 W measured 117.93 nm. The pick is still untested.'
    elif n==7:
        latest='18.300 W measured 51.93 nm. Test the pick next.'
    elif n==8:
        latest='21.970 W measured 25.04 nm, the best score so far.'
    elif n==9:
        latest='25.640 W measured 64.46 nm. The pick holds.'
    else:
        latest=f"{P[st['ids'][-1]]:.3f} W measured {st['ys'][-1]:.2f} nm."
    if compressed and n>=6:
        latest={6:'31.145 W measured 117.93 nm.',7:'18.300 W measured 51.93 nm.',
                8:'21.970 W measured 25.04 nm.'}[n]
    textat(fig,x,header-dh*.80,latest,10.6 if not compressed else 10,MUTED)
    ax=axes(fig,(x,y,w,h-1.34*dh))
    draw(ax,st)
    return ax


def audit(fig,rect,st,truth):
    x,y,w,h=rect
    textat(fig,x,y+h,'Full sweep check',13,INK,True)
    textat(fig,x+w,y+h,'Best  21.970 W',12,BLUE,True,'right')
    textat(fig,x,y+h-.0208,'The five gray scores were hidden throughout the search.',10.6,MUTED)
    ax=axes(fig,(x,y,w,h-.03484))
    ix=np.arange(len(P))
    unseen=np.setdiff1d(ix,st['ids'])
    ax.scatter(P[st['ids']],truth[st['ids']],fc=INK,ec='white',s=58,lw=1.1,zorder=4)
    ax.scatter(P[unseen],truth[unseen],facecolor='none',edgecolor=NEUTRAL,s=57,lw=1.8,zorder=4)
    j=truth.argmin()
    ax.scatter(P[j],truth[j],s=222,fc='none',ec=BLUE,lw=2.2,zorder=5)
    ax.annotate('25.04 nm',xy=(P[j],truth[j]),xytext=(19.0,93),fontsize=12.5,weight='bold',
                color=BLUE,ha='center',arrowprops=dict(arrowstyle='-',color=BLUE,lw=1.35,shrinkB=9))
    return ax


def save(fig,base,exts=('png','svg')):
    for ext in exts:
        fig.savefig(OUT/f'{base}.{ext}',dpi=200,facecolor=WHITE)
    plt.close(fig)


def overview(logs,truth):
    fig=plt.figure(figsize=(14,16.6))
    textat(fig,.038,.962,'How the model found 21.970 W',27,INK,True)
    textat(fig,.038,.926,'40 kHz   /   125 μm spot      •      14 candidate powers      •      The model refits after every measurement.',13,MUTED)
    key(fig,.038,.889,11.7)
    line(fig,.038,.968,.865)
    boxes=[(.07+.472*(i%2),.700-.192*(i//2),.423,.139) for i in range(8)]
    for st,rect in zip(logs,boxes):
        panel(fig,rect,st)
    audit(fig,boxes[7],logs[-1],truth)
    fig.text(.011,.469,'Surface score J (nm)    ·    Lower is better',rotation=90,va='center',fontsize=12,color=MUTED)
    textat(fig,.522,.080,'Laser power (W)',12,MUTED,align='center')
    line(fig,.038,.968,.062)
    textat(fig,.038,.040,'Trial 6 first recommended 21.970 W. Trial 8 measured it. The search stopped after trial 9.',13,INK,True)
    textat(fig,.038,.018,'The pick minimizes the predicted mean over 14 powers. The next trial minimizes the mean minus two model SDs over untested powers.',10.6,MUTED)
    save(fig,'power-search',('png','svg','pdf'))


def slide(logs):
    fig=plt.figure(figsize=(16,9))
    textat(fig,.034,.933,'The model picked 21.970 W two trials before testing it',23,INK,True)
    textat(fig,.034,.873,'40 kHz   /   125 μm spot     •     14 candidate powers     •     Lower scores are better',12,MUTED)
    key(fig,.034,.813,11.4)
    line(fig,.034,.97,.772)
    for i,st in enumerate(logs[:6]):
        panel(fig,(.059+.315*(i%3),.477-.34*(i//3),.275,.251),st,True)
    fig.text(.011,.436,'Surface score J (nm)',rotation=90,va='center',fontsize=12,color=MUTED)
    textat(fig,.51,.077,'Laser power (W)',11,MUTED,align='center')
    textat(fig,.034,.034,'Trial 9 measured 64.46 nm at 25.640 W. The search stopped with 21.970 W as the recommendation and 25.04 nm as the best measured score.',11.3,INK,True)
    return fig


def page(st):
    n=st['n']; r=st['r']; q=st['q']
    fig=plt.figure(figsize=(14.4,8.1))
    textat(fig,.044,.93,f'After {n} measurements',23,INK,True)
    textat(fig,.95,.93,'40 kHz    /    125 μm    /    14 powers',12,MUTED,align='right')
    key(fig,.044,.845,11.6)
    ax=axes(fig,(.087,.287,.855,.495),True)
    ax.set_ylabel('Surface score J (nm)',size=13,labelpad=10)
    ax.set_xlabel('Laser power (W)',size=13,labelpad=9)
    draw(ax,st,True)
    line(fig,.044,.95,.181)
    textat(fig,.045,.13,'Recommended power',12,MUTED)
    textat(fig,.045,.071,f'{P[r]:.3f} W',22,BLUE,True)
    textat(fig,.35,.13,'Next experiment',12,MUTED)
    textat(fig,.35,.071,'Stop' if q is None else f'{P[q]:.3f} W',22,TEAL if q is None else ORANGE,True)
    textat(fig,.63,.13,'Initial powers' if n==3 else 'Latest measurement',12,MUTED)
    new='10.960, 12.795, 14.630 W' if n==3 else f"{P[st['ids'][-1]]:.3f} W   /   {st['ys'][-1]:.2f} nm"
    textat(fig,.63,.071,new,16,INK,True)
    return fig


if __name__=='__main__':
    logs,truth=model()
    export(logs)
    overview(logs,truth)
    save(slide(logs),'slide',('png','svg','pdf'))
    with PdfPages(OUT/'rounds.pdf') as pages:
        for st in logs:
            fig=page(st)
            pages.savefig(fig)
            save(fig,f"round-{st['n']}",('png',))
