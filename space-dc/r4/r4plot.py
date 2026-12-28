import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','axes.axisbelow':True}); b,o,g='#2a78d6','#eb6834','#6b6b6b'
M=json.load(open('../debris/mmod.json')); f,ax=plt.subplots(figsize=(11,4.4)); L=['암모니아 루프 둘 다 상실','랙 냉각수 순환 상실','합계: 냉각을 모두 잃음']; k=['P_암모니아둘다','P_물상실','P_전체냉각상실']
for i,(n,c) in enumerate((('3차',o),('4차',b))):
    v=[M['냉각 '+n][q]*100 for q in k]; y=np.arange(3)+(-.19 if i==0 else .19); ax.barh(y,v,.34,color=c,label=n+' 설계'); [ax.text(a+.1,q,f'{a:.1f}%',va='center') for a,q in zip(v,y)]
ax.set_yticks(range(3),L); ax.invert_yaxis(); ax.set_xlim(0,9); ax.grid(axis='y',visible=False); ax.set_xlabel('5년 안에 일어날 확률 (%)'); ax.legend(frameon=False,loc='upper right'); ax.set_title('펌프를 서로 다른 모델로 나눠 냉각 상실을 7.7%에서 1.9%로 낮췄다',loc='left',weight='bold'); f.tight_layout(); f.savefig('cooling_reliability_r4.png',dpi=130)
import sys; sys.argv=['x','1','50']; sys.path.insert(0,'../reentry'); import os; os.chdir('../reentry'); import sim6 as S
r=S.case(S.R['평균'],off=(.01,.01),mis=(.01,.05,.05))[0]; J=json.load(open('mc.json')); F=np.array(J['foot'])[:,2]; os.chdir('../report')
f,a=plt.subplots(3,1,figsize=(11,9.6),height_ratios=[1.2,1,1]); t=r[:,0]/3600
a[0].plot(t,r[:,1],color=b,lw=2.2); on=r[:,6]>0; [a[0].axvspan(t[s],t[e],color=o,alpha=.35,lw=0) for s,e in zip(np.flatnonzero(np.diff(np.r_[0,on])==1),np.flatnonzero(np.diff(np.r_[on,0])==-1))]; a[0].set_ylabel('고도 (km)'); a[0].set_ylim(80,320); a[0].text(1.35,95,'주황 띠: 분사 구간',color=o,weight='bold'); a[0].set_title('세 번 나눠 분사해 4시간 만에 대기권에 들어간다 (평균 태양활동)',loc='left',weight='bold')
a[1].plot(t,r[:,2],color=b,lw=2.2); a[1].set_ylabel('자세 오차 (도)'); a[1].set_xlabel('첫 궤도 시작 뒤 시간 (h)'); a[1].set_ylim(0,None)
a[2].hist(F,40,color=b); a[2].set_xlabel('낙하 지점의 진행 방향 편차 (km), 정상 분사 경우'); a[2].set_ylabel('경우 수'); f.tight_layout(); f.savefig('reentry.png',dpi=130)
q=json.load(open('../rack/rack_sine.json')); p=json.load(open('../rack/rack_sine_nocone.json')); f,ax=plt.subplots(figsize=(11,4.2)); L=['발사 방향','가로 Y','가로 Z']; K=['축','가로 Y','가로 Z']
for i,(d,c,n) in enumerate(((p,o,'지지대 보강 전'),(q,b,'4차 (원뿔 지지대)'))):
    v=[d[x]['랙 질량 환산 노칭 후'] for x in K]; y=np.arange(3)+(-.19 if i==0 else .19); ax.barh(y,v,.34,color=c,label=n); [ax.text(z+.2,w,f'{z:.1f} g',va='center') for z,w in zip(v,y)]
ax.set_yticks(range(3),L); ax.invert_yaxis(); ax.set_xlim(0,22); ax.grid(axis='y',visible=False); ax.legend(frameon=False,loc='lower right'); ax.set_xlabel('정현파 시험 수준에서 랙이 받는 가속도 (g, 감쇠 3%, 노칭 뒤)'); ax.set_title('원뿔 지지대가 랙의 축 방향 진동을 절반 아래로 줄였다',loc='left',weight='bold'); f.tight_layout(); f.savefig('rack_sine.png',dpi=130)
