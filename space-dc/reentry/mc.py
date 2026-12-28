"""재진입 몬테카를로(6자유도 -> 파편 3자유도), 파편 소멸(집중질량, ORSAT 방식 단순화), 지상 피해 기댓값"""
import json,sys,numpy as np
from numba import njit
from multiprocessing import Pool
import sim6 as S; P=S.P
DV3=float(sys.argv[2]) if len(sys.argv)>2 else 50.
US=np.array([[0,1.225],[10,.4135],[20,.0889],[30,.0184],[40,.0040],[50,1.03e-3],[60,3.1e-4],[70,8.28e-5],[80,1.85e-5],[90,3.42e-6],[100,5.6e-7],[110,9.7e-8]])
@njit(cache=True)
def frag(r,v,bc,hs,lr,kr,MU,RE,hb,bci,nose):
    """탄도 3자유도. hb 까지 온전체 탄도계수 bci, 이후 bc. 반환: 진행각(rad), 충돌속도, 냉벽 정체점 열량(J/m2, 곡률 nose), 최대 열속"""
    x=r.copy(); u=v.copy(); a0=np.arctan2(x[1],x[0]); w=np.array([0.,0.,0.]); Q=0.; qm=0.; t=0.
    while t<8000:
        R=np.sqrt((x**2).sum()); h=(R-RE)/1e3
        if h<=0: break
        rho=np.exp(np.interp(h,hs,lr))*(kr if h>85 else 1+(kr-1)*.3); V=np.sqrt((u**2).sum()); b=bci if h>hb else bc
        D=.5*rho*V*V/b; dt=min(.5,.02*V/(D+9.8)); dt=max(dt,.005)
        if h<=hb: q=1.7415e-4*np.sqrt(rho/nose)*V**3; Q+=q*dt; qm=max(qm,q)
        u=u+(-MU*x/R**3-D*u/V)*dt; x=x+u*dt; t+=dt
    a=np.arctan2(x[1],x[0])-a0; 
    if a<-1e-3: a+=2*np.pi
    return a,V,Q,qm,t
MAT={'Al':(1100,850,390e3,.3,2700),'Ti':(750,1940,400e3,.5,4430),'Steel':(600,1700,270e3,.7,7900),'Cu':(430,1356,205e3,.5,8960),'CFRP':(1200,3000,9e6,.85,1600),'Glass':(1000,1700,5e5,.8,2300)}
# 이름, 개수, 질량, 재질, 길이, 폭(지름), 벽두께 -> 단순화한 부품. 재질 일부는 가정
FR=[('몸통 CFRP 패널',24,30.,'CFRP',1.8,1.3),('방열판 패널',20,85.,'Al',6.,2.),('방열판 붐 CFRP',12,5.,'CFRP',3.4,.15),('전지판 붐 CFRP',24,3.,'CFRP',4.,.09),('압력용기 Al 조각',4,125.,'Al',2.,1.3),('랙 고정틀 Al',4,30.,'Al',1.1,1.),('랙 강재 틀 조각',6,30.,'Steel',1.1,.5),('연산 트레이(강재 껍데기와 구리 냉각판)',18,29.,'Cu',.8,.54),('스위치 트레이',9,17.,'Cu',.8,.54),('랙 구리 모선과 매니폴드',4,60.,'Cu',2.,.1),('제논 탱크(Ti 내피 CFRP)',2,28.,'CFRP',.66,.66),('히드라진 탱크 Ti',2,30.,'Ti',.92,.92),('반작용 휠 강재',4,12.,'Steel',.35,.35),('홀 추력기',4,14.,'Steel',.25,.25),('배터리 묶음',40,8.5,'Steel',.3,.2),('레이저 단말 유리',4,6.,'Glass',.25,.25),('펌프',8,8.,'Steel',.3,.15),('변환기',4,45.,'Al',.4,.4),
 # r5: 검토에서 빠졌다고 지적된 부품. 전체 질량을 건조 질량에 맞춤
 ('전지 담요 조각 (폴리이미드, 셀)',96,26.5,'Glass',2.4,2.),('전지판 통, 팔, 끝대',12,38.,'CFRP',2.5,.3),('방열판 헤더 2 m 조각',80,10.,'Al',2.,.044),('회전 이음',80,2.6,'Al',.16,.06),('열교환기 (스테인리스)',4,32.,'Steel',.5,.25),
 ('배선 묶음',30,8.,'Cu',1.,.05),('시트, 이음쇠 (Ti)',150,1.2,'Ti',.1,.06),('갑판과 원뿔 CFRP',16,28.,'CFRP',1.2,.9),('배관, 밸브, 봉입 덕트',40,5.,'Al',.8,.04),('비행컴퓨터, PPU 상자',14,14.,'Al',.3,.25)]
def demise(f,r,v,lr,kr=1.,hb=78.):
    n,c,m,mt,L,W=f; cp,Tm,hf,ep,_=MAT[mt]; A=np.pi/4*L*W if L==W else L*W*.6; bc=m/(1.2*A); nose=max(.05,W/2)
    a,V,Q,qm,t=frag(r,v,bc,S_H,lr,kr,P.MU,P.RE,hb,150.,nose); Aw=4*A   # 회전 평균 표면적
    abs_=.25*Q*Aw; need=m*(cp*(Tm-300)+hf); rad=ep*5.67e-8*Tm**4*Aw*60.   # 60초 동안 녹는점에서 복사로 잃는 열
    return dict(name=n,n=c,m=m,bc=bc,V=V,E=.5*m*V*V,heat=max(0,abs_-rad)/need,ang=a,AC=(np.sqrt(.36)+np.sqrt(A))**2)
S_H=np.r_[US[:-1,0],np.arange(110,420,2.)]
def table(nm): 
    l=S.R[nm]; return np.r_[np.log(US[:-1,1]),np.interp(np.arange(110,420,2.),S.H,l)]
def one(i):
    g=np.random.default_rng(i); nm=['극소','평균','극대'][g.integers(3)]; kr=np.exp(g.normal(0,.2)); fm=110*(1+g.normal(0,.01)); out=i%10==9
    ex=[(1+g.normal(0,.01)) for _ in range(3)]; bu=tuple((a+g.normal(0,.003),d*e) for (a,d),e in zip(((3.,15.),(3.+2*np.pi,15.),(3.+4*np.pi,DV3)),ex))
    try: o,r,v,lost,wbr,rcs,me,bt,m,ib=S.case(S.R[nm],kr=kr,Fm=fm,off=g.normal(0,.015,2),mis=g.normal(0,1,3)*np.array([.01,.05,.05]),cp=(g.normal(0,.05),g.normal(0,.05),g.normal(0,.05)),err=g.normal(0,.03,4),burns=bu,tf=g.uniform(1,1500) if out else -1.,td=g.uniform(1,10))
    except Exception as e: return None
    if o[-1,1]>112: return dict(i=i,ok=False,out=out,rcs=rcs,lost=lost,me=np.degrees(me))
    a0=o[-1,7]; a110=np.arctan2(r[1],r[0]); lr=table(nm); A=[]
    for bc in(15.,60.,250.,1000.): A.append(a0+frag(r,v,bc,S_H,lr,kr,P.MU,P.RE,g.normal(78,4),150.,.3)[0])
    return dict(i=i,ok=True,out=out,rcs=rcs,lost=lost,me=np.degrees(me),wbr=wbr,bt=bt/60,ang=A,t=o[-1,0]/3600)
if __name__=='__main__':
    N=int(sys.argv[1]); one(0)
    with Pool(4) as p: Z=[z for z in p.map(one,range(N),chunksize=4) if z]
    ok=[z for z in Z if z['ok']]; n4=[z for z in ok if not z['out']]; o4=[z for z in ok if z['out']]; km=P.RE/1e3
    An=np.array([z['ang'] for z in n4]); med=np.median(An[:,2]); F=(An-med)*km
    res=dict(N=len(Z),재진입_성공=len(ok),자세상실=sum(z['lost']>0 for z in Z),RCS_kg_중앙=float(np.median([z['rcs'] for z in Z])),RCS_kg_99=float(np.percentile([z['rcs'] for z in Z],99)),최대자세오차_99=float(np.percentile([z['me'] for z in Z],99)),날개파손_km=[float(x) for x in np.percentile([z['wbr'] for z in ok],[5,50,95])],연소분=float(np.median([z['bt'] for z in n4])),낙하_진행방향_km={'0.5%':float(np.percentile(F,.5)),'50%':float(np.median(F)),'99.5%':float(np.percentile(F,99.5))},추력기고장_추가_km=[float(x) for x in np.percentile((np.array([z['ang'] for z in o4])-med)*km,[1,99])] if o4 else None)
    # 소멸
    o,r,v,*_=S.case(S.R['평균']); lr=table('평균'); D=[demise(f,r,v,lr) for f in FR]
    AC=sum(d['n']*d['AC'] for d in D if d['heat']<1 and d['E']>15 and '담요' not in d['name']); sv=sum(d['n']*d['m'] for d in D if d['heat']<1)
    for d in D: print(f"{d['name']:28s} x{d['n']:3d} {d['m']:6.1f} kg BC {d['bc']:6.1f} 충돌 {d['V']:5.0f} m/s 열비 {d['heat']:5.2f} {'소멸' if d['heat']>=1 else '생존'}")
    M=S.S['mass']['dry']; AC2=.05627*M**.7563; tm=sum(f[1]*f[2] for f in FR)
    def ac(k,bl): return sum(d['n']*d['AC'] for d in D if d['heat']*k<1 and d['E']>15 and (bl or '담요' not in d['name']))
    rg=[ac(1.5,0),ac(1.,0),ac(.67,1)]   # 담요는 접착층이 분해되면 15 J 아래 셀 조각으로 흩어진다고 보는 경우와 통째로 남는 경우
    fb=frag(r,v,7.7,S_H,lr,1.,P.MU,P.RE,130.,7.7,1.); Tb=(fb[3]/(1.7*5.67e-8))**.25; print('담요 최고 온도 K',Tb); print('부품 목록 질량',tm,'건조',M,'피해면적 낮음, 중간, 높음',rg); pop=8.4e9/5.101e14*.85   # 98도 궤도 위도 가중 보정 0.85 (어림)
    res.update(생존질량_kg=sv,피해면적_부품합_m2=AC,피해면적_경험식_m2=AC2,인구밀도=pop,통제실패시_피해기댓값=[AC2*pop,AC*pop],피해면적_범위=rg,기댓값_범위=[x*pop for x in rg],목록질량=tm,담요온도_K=float(Tb),필요_통제성공률=[1-1e-4/(x*pop) for x in (min(rg),AC,max(rg),AC2)])
    json.dump(dict(res=res,demise=D,foot=F.tolist()),open('mc.json','w'),ensure_ascii=False,indent=1,default=float); print(json.dumps(res,ensure_ascii=False,indent=1,default=float))
