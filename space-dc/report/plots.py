import sys,json,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B='/mnt/project-files/space-dc/'; [sys.path.insert(0,B+d) for d in('calc','thermal','orbit')]
import params as P, yearsim as Y
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.7,'axes.axisbelow':True})
b,o,g='#2a78d6','#eb6834','#6b6b6b'
R={d:Y.run(24.,d) for d in(1.,.88)}
f,ax=plt.subplots(figsize=(11,5.2))
for d,c,l in((1.,b,'1년차'),(.88,o,'5년차')):
    x=R[d]; dy=(x[:,0]//86400).astype(int); m=np.bincount(dy,x[:,4])/np.bincount(dy)/1e3; m=m[:365]; ax.plot(m,color=c,lw=2.2); ax.text(367,m[-1],l,color=c,va='center',weight='bold')
ax.set(xlabel='1월 1일부터 지난 날수',ylabel='하루 평균 연산 전력 (kW)',ylim=(0,140),xlim=(0,395)); ax.set_title('겨울 식 계절과 태양 각도 때문에 11~2월에 연산이 준다',loc='left',weight='bold'); f.tight_layout(); f.savefig('year_power.png',dpi=130)
x=R[1.]; e=[i for i in np.flatnonzero((x[:,0]>354*86400)&(x[:,2]==0)) if x[i-1,2]==1][0]; k0=e-20; n=int(96.7*60/60)+30; q=x[k0:k0+n]; t=(q[:,0]-x[e,0])/60
f,a=plt.subplots(3,1,figsize=(11,8),sharex=True)
a[0].plot(t,q[:,3]/1e3,color=b,lw=2.2); a[0].plot(t,q[:,4]/1e3,color=o,lw=2.2); a[0].text(60,q[60,3]/1e3+6,'전지판 출력',color=b,weight='bold'); a[0].text(60,q[60,4]/1e3-22,'연산 전력',color=o,weight='bold'); a[0].set_ylabel('kW'); a[0].set_ylim(0,205)
a[1].plot(t,q[:,5]/1e3,color=b,lw=2.2); a[1].set_ylabel('배터리 (kWh)'); a[1].set_ylim(0,27)
a[2].plot(t,q[:,6]-273.15,color=b,lw=2.2); a[2].plot(t,q[:,8]-273.15,color=o,lw=2.2); a[2].text(62,q[62,6]-273.15+16,'방열판',color=b,weight='bold'); a[2].text(62,q[62,8]-273.15-24,'전지판',color=o,weight='bold'); a[2].set_ylabel('온도 (°C)'); a[2].set_ylim(-75,70); a[2].set_xlabel('그늘에 들어간 뒤 지난 시간 (분)')
w=t[q[:,2]==0]; [i.axvspan(w[0],w[0]+(w<40).sum(),color='#d9d9d9',alpha=.6,lw=0) for i in a]; a[0].set_title('12월 하순 한 바퀴: 그늘 21분 동안 연산을 재우고 배터리로 버틴다',loc='left',weight='bold'); f.tight_layout(); f.savefig('eclipse_orbit.png',dpi=130)
z=np.load(B+'thermal/panel_nominal.npz'); xs=np.load(B+'thermal/radmap.npz')['xs']; ys=np.load(B+'thermal/radmap.npz')['ys']
f,a=plt.subplots(2,1,figsize=(11,6.6))
for i,(v,l,cm) in enumerate(((z['Tm']-273.15,'면재 온도 (°C)','Blues'),(z['E'],'받는 환경열 (W/m², 양면 합)','Oranges'))):
    h=a[i].pcolormesh(ys,xs,v,cmap=cm,shading='nearest'); a[i].grid(False); f.colorbar(h,ax=a[i],label=l); a[i].set_ylabel('x (m), 위가 태양 쪽')
a[1].set_xlabel('몸통 중심에서 거리 (m)'); a[0].set_title('방열판 한쪽 날개, 요소 1,920개 결과',loc='left',weight='bold'); f.tight_layout(); f.savefig('radiator_map.png',dpi=130)
S=json.load(open(B+'calc/sizing.json'))['mass']; I=sorted([(n.split(' (')[0],m*(1+c)) for n,m,c in S['items']]+[('추진제 (전기추진+화학)',S['prop_EP']+S['prop_chem'])],key=lambda q:q[1])
f,ax=plt.subplots(figsize=(11,7)); ax.barh([i[0] for i in I],[i[1] for i in I],color=b,height=.68); [ax.text(v+30,i,f'{v:,.0f}',va='center') for i,(n,v) in enumerate(I)]; ax.set_xlabel('kg (여유 포함)'); ax.grid(axis='y',visible=False); ax.set_title(f"발사 질량 {S['launch']/1e3:.1f} t 가운데 전지와 방열판이 가장 무겁다",loc='left',weight='bold'); f.tight_layout(); f.savefig('mass.png',dpi=130)
print((x:=sum(v for n,v in I if '전지 ' in n or '태양전지' in n or '방열' in n))/S['launch'], 'maxdis')
