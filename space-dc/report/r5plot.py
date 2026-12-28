import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','axes.axisbelow':True}); b,o,g='#2a78d6','#eb6834','#6b6b6b'
M=json.load(open('../debris/mmod.json'))['냉각 5차']; f,ax=plt.subplots(figsize=(11,4.8)); K=[('주회로 (암모니아) 상실','P_주회로'),('랙 냉각수 순환 상실','P_물'),('펌프 제어와 전원 상실','P_제어'),('저온 회로 완전 상실','P_저온회로_완전상실'),('합계: 냉각을 모두 잃음','P_전체냉각상실')]
for i,(n,k) in enumerate(K):
    l,m,h=[v*100 for v in M[k]]; c=b if i<4 else o; ax.plot([l,h],[i,i],color=c,lw=9,alpha=.35,solid_capstyle='round'); ax.plot(m,i,'o',color=c,ms=11); ax.text(h+.5,i,f'{m:.1f}%  ({l:.1f}~{h:.1f}%)',va='center')
ax.set_yticks(range(5),[k[0] for k in K]); ax.invert_yaxis(); ax.set_xlim(0,24); ax.grid(axis='y',visible=False); ax.set_xlabel('5년 안에 일어날 확률 (%). 점은 중앙값, 띠는 가정한 고장률 범위에서 나온 5~95%'); ax.set_title(f"5년 안에 냉각을 모두 잃을 확률은 약 {M['P_전체냉각상실'][1]*100:.0f}%이다",loc='left',weight='bold'); f.tight_layout(); f.savefig('cooling_reliability_r5.png',dpi=130)
f,ax=plt.subplots(figsize=(11,3.9)); V=[('1차',9.8),('2차',11.7),('3차',12.3),('4차',13.0),('5차',json.load(open('../calc/sizing.json'))['mass']['launch']/1e3)]
ax.bar([v[0] for v in V],[v[1] for v in V],color=[b]*4+[o],width=.55); [ax.text(i,v[1]-1.1,f'{v[1]:.1f} t',ha='center',weight='bold',color='white') for i,v in enumerate(V)]; ax.axhline(13.8,color=g,ls='--',lw=1.6); ax.text(4.42,14.1,'발사체 한계 13.8 t (역산값)',ha='right',color=g); ax.set_ylim(0,16.5); ax.set_ylabel('발사 질량 (t)'); ax.grid(axis='x',visible=False); ax.set_title('검토에서 빠진 부품이 드러날 때마다 위성이 무거워졌다',loc='left',weight='bold'); f.tight_layout(); f.savefig('mass_history.png',dpi=130)
import sys; sys.argv=['x','1','50']; sys.path.insert(0,'../reentry'); import os; os.chdir('../reentry'); import sim6 as S
r=S.case(S.R['평균'],off=(.01,.01),mis=(.01,.05,.05))[0]; J=json.load(open('mc.json')); F=np.array(J['foot'])[:,2]; os.chdir('../report')
f,a=plt.subplots(3,1,figsize=(11,9.6),height_ratios=[1.2,1,1]); t=r[:,0]/3600
a[0].plot(t,r[:,1],color=b,lw=2.2); on=r[:,6]>0; [a[0].axvspan(t[s],t[e],color=o,alpha=.35,lw=0) for s,e in zip(np.flatnonzero(np.diff(np.r_[0,on])==1),np.flatnonzero(np.diff(np.r_[on,0])==-1))]; a[0].set_ylabel('고도 (km)'); a[0].set_ylim(80,320); a[0].text(1.35,95,'주황 띠: 분사 구간',color=o,weight='bold'); a[0].set_title('세 번 나눠 분사해 4시간 만에 대기권에 들어간다 (평균 태양활동)',loc='left',weight='bold')
a[1].plot(t,r[:,2],color=b,lw=2.2); a[1].set_ylabel('자세 오차 (도)'); a[1].set_xlabel('첫 궤도 시작 뒤 시간 (h)'); a[1].set_ylim(0,None)
a[2].hist(F,40,color=b); a[2].set_xlabel('낙하 지점의 진행 방향 편차 (km), 정상 분사 경우'); a[2].set_ylabel('경우 수'); f.tight_layout(); f.savefig('reentry.png',dpi=130)
q=json.load(open('../rack/rack_sine.json')); p=json.load(open('../rack/rack_sine_nocone.json')); f,ax=plt.subplots(figsize=(11,4.2)); L=['발사 방향','가로 Y','가로 Z']; K=['축','가로 Y','가로 Z']
for i,(d,c,n) in enumerate(((p,o,'지지대 보강 전'),(q,b,'5차 (원뿔 지지대, 연성 해석)'))):
    v=[d[x]['랙 질량 환산 노칭 후'] for x in K]; y=np.arange(3)+(-.19 if i==0 else .19); ax.barh(y,v,.34,color=c,label=n); [ax.text(z+.2,w,f'{z:.1f} g',va='center') for z,w in zip(v,y)]
ax.set_yticks(range(3),L); ax.invert_yaxis(); ax.set_xlim(0,22); ax.grid(axis='y',visible=False); ax.legend(frameon=False,loc='lower right'); ax.set_xlabel('정현파 시험 수준에서 랙이 받는 가속도 (g, 감쇠 3%, 노칭 뒤)'); ax.set_title('원뿔 지지대가 랙의 축 방향 진동을 절반 아래로 줄였다',loc='left',weight='bold'); f.tight_layout(); f.savefig('rack_sine.png',dpi=130)
