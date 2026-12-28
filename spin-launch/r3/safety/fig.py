import json,pickle,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from coil_loss2 import *
C=['#257de0','#f47230','#00b894'];I2='#666666'
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':I2,'xtick.color':I2,'ytick.color':I2,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#ececec','lines.linewidth':2,'figure.dpi':140,'savefig.bbox':'tight','axes.titlesize':11,'axes.titlelocation':'left','legend.frameon':False,'axes.axisbelow':True})
def hist(N,g0,f,t0,um=8e6):
    o,H=run(N,g0,np.array(f,float),np.array(t0,float),um,.3,(1,));return np.arange(len(H))*.2-300,H[:,1]*1e3
fig,ax=plt.subplots(1,2,figsize=(11,3.8),sharey=True)
f=np.zeros(8);f[0]=1
for c,(l,a) in zip(C,(('현재안 8분할: 끝 유닛 1개 소실',(8,.05,f,np.full(8,.3),4e6)),('겹침 12회로, 간격 65 mm: 2개 소실',(8,.065,np.full(8,2/12),np.full(8,.3))),('겹침 12회로, 간격 65 mm: 4개 소실',(8,.065,np.full(8,4/12),np.full(8,.3))))):
    t,h=hist(*a);ax[0].plot(t,h,color=c,label=l)
ax[0].axhline(5,color=I2,lw=1);ax[0].text(-90,7,'접촉으로 본 한계 5 mm',color=I2,fontsize=9);ax[0].set(xlim=(-100,1000),ylim=(0,105),xlabel='소실 시작 뒤 시간 (ms)',ylabel='가장 좁은 곳의 레일 간격 (mm)',title='코일 회로가 꺼질 때 레일 간격');ax[0].legend(fontsize=9,loc='upper right')
d=json.load(open('coil_loss2.json'));x=np.arange(3)
for i,(N,c) in enumerate(zip((8,12,16),C)):
    v=[min([q['min_gap_mm'] or 0 for q in d if q['kind'].startswith('전체') and q['N']==N and q['g0']==65 and q['lost']==k]) for k in (1,2,3)]
    b=ax[1].bar(x+(i-1)*.27,v,.25,color=c,label=f'{N}회로')
    for xx,vv in zip(x,v): ax[1].text(xx+(i-1)*.27,vv+1.5,f'{vv:.0f}' if vv else '접촉',ha='center',fontsize=9)
ax[1].set(xticks=x,xticklabels=['1개 소실','2개 소실','3개 소실'],title='전체 길이 겹침 회로, 정상 간격 65 mm: 남는 최소 간격');ax[1].grid(axis='x',visible=False);ax[1].legend(fontsize=9,ncol=3,loc='upper right');fig.tight_layout();fig.savefig('coil_loss.png')
H=pickle.load(open('/tmp/brakeH.pkl','rb'));o=json.load(open('brake.json'))
fig,ax=plt.subplots(1,2,figsize=(11,3.8))
for c,n in zip(C,('모터 + 저항 띠','선형 모터 역추진 150 MW','정전, 저항 띠만')): h=H[n];ax[0].plot(h[:,0],h[:,1],color=c,label=n)
ax[0].set(xlim=(0,300),ylim=(0,2200),xlabel='제동 시작 뒤 시간 (s)',ylabel='속도 (m/s)',title='발사체를 실은 채 링 안에서 비상 제동');ax[0].legend(fontsize=9,loc='upper right')
L=np.linspace(0,45,50);k=o['slipper']['dT_full_load']/43.218;ax[1].plot(L,k*L,color=C[0]);ax[1].axhline(1480,color=I2,lw=1);ax[1].text(24,1250,'강철이 녹기 시작 (약 1,480 K 상승)',color=I2,fontsize=9)
for l,n in ((o['touch_load_MN']['2_of_12'],'12회로 중 2개 소실 뒤 바깥 접촉'),(43.2,'자석 전부 소실')): ax[1].plot(l,k*l,'o',ms=8,color=C[1]);ax[1].annotate(n,(l,k*l),xytext=(-8,8) if l>40 else (10,-12),textcoords='offset points',ha='right' if l>40 else 'left',fontsize=9)
ax[1].set(xlabel='받침이 받는 힘 (MN)',ylabel='한 번 지날 때 레일 표면 온도 상승 (K)',ylim=(0,3800),title='비상 받침 레일의 마찰열 (마찰계수 0.02)');fig.tight_layout();fig.savefig('brake.png')
