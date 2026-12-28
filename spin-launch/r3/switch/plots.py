import sys; sys.path.insert(0,'../../accel')
import numpy as np, json
from common import plt,C,INK,INK2
from dyn import *
m=json.load(open('final_map.json')); d24=json.load(open('d24.json'))
fig,ax=plt.subplots(1,3,figsize=(13,3.9)); z=np.linspace(-.6,3.1,400)
F=np.array([[forces(a,w,0.) for a in z] for w in(0.,.6)])
for i,n in enumerate(('이송 구간(매끈함)','고정 구간(차로별 돌출면)')):
    ax[0].plot(z,F[i,:,0],color=C[i],label=n); ax[1].plot(z,F[i,:,1],color=C[i],label=n)
ax[0].plot([q['z'] for q in d24],[-q['Fx']*LE for q in d24],'o',color=INK,ms=4,label='직접 해석(홈 24 mm)')
ax[0].axhline(43.2,color=INK2,lw=1);ax[0].text(3.1,43.35,'필요 43.2',color=INK2,ha='right');ax[0].set(xlabel='썰매 높이 z (m)',ylabel='레일 쪽 인력 (MN)',title='간격 50 mm에서 인력',ylim=(34,50));ax[0].legend(loc='lower center',fontsize=8)
ax[1].axhline(0,color=INK2,lw=.8);ax[1].set(xlabel='썰매 높이 z (m)',ylabel='위로 미는 힘 (MN)',title='가운데(1.25 m)에서 양쪽 차로로 갈라짐')
for a in ax[:2]:
    for q,t in((0,'A'),(2.5,'B')): a.axvline(q,color='#cccccc',lw=1,ls=':');a.text(q+.05,a.get_ylim()[0]+.03*np.ptp(a.get_ylim()),t,color=INK2)
def tr(kind,t0,sd=1):
    h=np.full((3000,6),np.nan);run(kind,t0,0.,sd,np.radians(.1),True,h,True,True,.6,4.,1.);h=h[~np.isnan(h[:,0])];return h
ax[2].axvspan(TT,TT+TR+TL,color='#f3f3f3',lw=0);ax[2].text(TT+.01,3.15,'고정 구간',color=INK2)
for k,t0,c,l in((0,0,C[0],'정상 이송'),(7,0,C[2],'지령 없음')): h=tr(k,t0);ax[2].plot(h[:,0],h[:,1],color=c,label=l,zorder=3)
for i,t0 in enumerate((.35,.5,.65,.8)): h=tr(1,t0);ax[2].plot(h[:,0],h[:,1],color=C[1],lw=1.2,label='들어올림 코일 정지(0.35~0.8 s)' if i==0 else None)
ax[2].axhline(1.25,color=INK2,lw=.8,ls='--');ax[2].set(xlabel='이송 시작 뒤 시간 (s)',ylabel='썰매 높이 z (m)',title='보조 코일이 살아 있으면 A나 B로',ylim=(-.9,3.4));ax[2].legend(fontsize=8,loc='upper left')
fig.tight_layout();fig.savefig('switch_result.png')
# 단면
f,a=plt.subplots(1,2,figsize=(9,6.2),sharey=True)
from matplotlib.patches import Rectangle as Rc, Circle
for x_,t,g in((a[0],'이송 구간',0),(a[1],'고정 구간(홈 24 mm를 5배로 그림)',1)):
    x_.grid(False); w=.12 if g else 0
    x_.add_patch(Rc((-1.49-.04,-1.3),.7,5.1,fc='#9a7b66')); x_.add_patch(Rc((-.84,-.9),.05-w,4.3,fc='#9a7b66')) if not g else None
    if g:
        for z0,z1 in((-.9,.6),(1.9,3.4)): x_.add_patch(Rc((-.79-w,z0),w,z1-z0,fc='#9a7b66'))
    for zc,al,n in((0,1,'A차로'),(2.5,.45,'B차로')):
        for q in(.645,.075,-.075,-.645): x_.add_patch(Rc((-.705,zc+q-.045),.09,.09,fc=C[1],alpha=al))
        x_.add_patch(Circle((0,zc),.4,fc=C[0],alpha=al*.7)); x_.text(.5,zc,n,va='center')
    x_.set(xlim=(-1.7,1.1),ylim=(-1.6,4.1),title=t,xlabel='x (m, 링 바깥쪽 +)',aspect='equal')
a[0].set_ylabel('z (m)');f.tight_layout();f.savefig('switch_section.png')
