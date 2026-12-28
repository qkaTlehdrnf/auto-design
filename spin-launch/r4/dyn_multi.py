"""여러 채널이 한 순간에 꺼질 때(공통 원인). dyn_cascade.py에 fk=8을 더한 것: 앞자리 TI의 십의 자리, 뒷자리 일의 자리 개수만큼 꺼짐.
RD=1이면 TD초(기본 2 ms) 뒤 고장 채널을 끄고 남은 채널이 지령을 나눠 받음, 0이면 못 알아챔. MD 0 꺼짐, 1 바깥으로 최대, 2 안쪽으로 최대, 3 반대 지령. UF 제어력/옆 힘, SRM 힘 변화율(정격) 배율. 실행: M=13600 R=3200 python3 dyn_multi.py
링 주행 중 간격 제어기 고장. 간격 x와 요 psi 2자유도 강체, 표준 레일. SI.
앞뒤 두 자리에 각각 독립 채널 N개, 전체 제어력 합 UT. 한 채널 고장을 TI초 뒤 떼어 낸다(9는 못 알아챔).
고장: 0 꺼짐, 1 바깥으로 최대, 2 안쪽으로 최대, 3 반대 지령, 4 앞자리 간격 센서 멈춤(다수결 없음), 5 제어 전원 전체 상실
nl: 고장과 같은 순간에 잃는 코일 회로 수(12개 중), tau: 전류가 줄어드는 시정수"""
import numpy as np, json, sys, os
from numba import njit, prange, set_num_threads
set_num_threads(int(os.environ.get('NT','1')))
import os,sys
from size import _I,_F,mag
M=float(os.environ.get("M","11000"));R=float(os.environ.get("R","2400"));RC=.1
F0_=M*2100.**2/R;I0,LAM,LK2=mag(F0_);SC=F0_/40.9e6
_A=np.linspace(0,1.3,131);_A2=np.interp(_A*I0,np.r_[0,.3,_I],np.r_[0,_F[0]/4,_F]);_A2/=np.interp(1.,_A,_A2);LS=2.7;KI=3e9*SC;TD=float(os.environ.get('TD','.002'));RD=int(os.environ.get('RD','1'));MD=int(os.environ.get('MD','0'));KC=float(os.environ.get('KC','.9'));CF=float(os.environ.get('CF','6.5e-8'));KAP=(np.interp(I0+.05,_I,_F)-np.interp(I0-.05,_I,_F))/.1;LM=2.0e-5;AG=KAP/LM/(I0*1e6);NG=float(os.environ.get('NG','3.6'))
# CF: 자속 보존 때 제어 코일 계수 J/N^2 (coupled.py). AG: 간격이 벌어지면 닫힌 주 코일 전류가 늘어나는 비율 1/m
@njit
def sim(seed,V,N,UT,fk,TI,AC,T,SR,LG,RG,KS):
    # SR 전체 힘 변화율 한계 N/s, LG 구동 시정수 s, RG 요철 rms m, KS 이득 배율
    np.random.seed(seed);dt=2e-5;FC=M*V*V/R;J=71e3*M/11130.*(1+.2*(2*np.random.rand()-1));ys=(np.arange(8)+.5)-4
    ub=UT/2/N;x=5e-4*np.random.randn();vx=0.;p=0.;w=0.;act=np.zeros((2,N));sr=SR/2/N*dt;Pp=0.;U2=0.;Up=0.;cnt=0;uo=np.zeros(2);ie=np.zeros(2);nd=25
    B=np.zeros((nd+1,4));t0=.15+.05*np.random.rand();n=int((t0+T)/dt);nh=int(8./(V*dt))+3;H=np.zeros(nh)
    ar=np.exp(-V*dt/5.);ea=np.sqrt(1-ar*ar);cor=1+.03*np.random.randn();fr=0.;fv=0.;mx=0.;sat=0;r=np.zeros(4)
    b0=FC*(cor-1)/2 # 힘 오차는 이미 적분 제어로 상쇄된 상태에서 시작
    for h in range(2):
        ie[h]=-b0/KI;uo[h]=b0
        for q in range(N): act[h,q]=b0/N
    for k in range(n):
        t=k*dt;flt=fk!=8 and t>=t0 and t<t0+TI;iso=fk!=8 and t>=t0+TI
        H[k%nh]=H[(k-1)%nh]*ar+RG*ea*np.random.randn()
        a=1.
        if t>=t0: a=AC[seed%AC.shape[0],min(int((t-t0)/dt),AC.shape[1]-1)]   # cascade.py가 준 총 전류 비
        gm=0.
        for j in range(8):
            lag=int((4-ys[j])/(V*dt));gm+=(x-p*ys[j]-(H[(k-lag)%nh] if lag<=k else 0.))/8
        a=min(a*(1+AG*gm),1.25)
        F=0.;Mz=0.
        for j in range(8):
            lag=int((4-ys[j])/(V*dt));g=x-p*ys[j]-(H[(k-lag)%nh] if lag<=k else 0.)
            f=-FC/8*cor*np.interp(a,_A,_A2)*np.exp(-g/LAM);F+=f;Mz-=ys[j]*f
        B[k%(nd+1),0]=x-p*LS+1e-4*np.random.randn();B[k%(nd+1),1]=x+p*LS+1e-4*np.random.randn()
        B[k%(nd+1),2]=vx-w*LS+.02*np.random.randn();B[k%(nd+1),3]=vx+w*LS+.02*np.random.randn()
        for q in range(4): r[q]=B[(k+1)%(nd+1),q] if k>nd else 0.
        if fk==4:
            if flt: r[0]=fr;r[2]=fv
            else: fr=r[0];fv=r[2]
        S=0.;D=0.
        for h in range(2):
            ie[h]+=r[h]*dt;lim=KI*abs(ie[h])
            if lim>UT/2: ie[h]=np.sign(ie[h])*UT/2/KI
            pre=0.
            if fk==7 and h==0: pre=-ub*min(max((t-(t0+TI-.005))/.005,0.),1.)
            c=pre-KS*265e6*SC*.166/LAM*r[h]-np.sqrt(KS)*1.35e6*SC*np.sqrt(.166/LAM*1200./R)*np.sqrt(M/11130./SC*R/1200.)*r[2+h]-KI*ie[h];na=N;tot=0.
            for m in range(N):
                u=min(max(c/na,-ub),ub) if na>0 else 0.
                if h==0 and m==0 and (fk==6 or fk==7) and t>=t0:
                    if t<t0+TI: u=-ub
                    else:
                        act[h,m]*=(1-dt/1e-3);tot+=act[h,m];continue
                if h==0 and m==0 and fk<4:
                    if flt: u=0. if fk==0 else (ub if fk==1 else (-ub if fk==2 else -u))
                    if iso: u=(0. if fk==0 else (ub if fk==1 else -ub))*max(0.,1-(t-t0-TI)/RC) if fk<3 else 0.  # RC초에 걸쳐 천천히 뺌
                if fk==5 and t>=t0: u=0.
                if fk==8 and t>=t0:
                    off=int(TI)//10 if h==0 else int(TI)%10
                    if m<off: u=0. if MD==0 or (RD==1 and t>=t0+TD) else (ub if MD==1 else (-ub if MD==2 else -u))
                    elif RD==1 and t>=t0+TD: u=min(max(c/(N-off),-ub),ub)
                act[h,m]+=min(max(dt/LG*(u-act[h,m]),-sr),sr);tot+=act[h,m]
            if t>.05:
                Pp=max(Pp,2*CF*abs(tot*(tot-uo[h])/dt));U2+=tot*tot;Up=max(Up,abs(tot));cnt+=1
            uo[h]=tot
            S+=tot;D+=(-LS*tot if h==0 else LS*tot)
        vx+=(FC+F+S)/M*dt;w+=(Mz+D)/J*dt;x+=vx*dt;p+=w*dt
        e=max(abs(x-4*p),abs(x+4*p));mx=max(mx,e)
        if e>.060: return 1.,t-t0,e,Pp,np.sqrt(U2/max(cnt,1)),Up
    return 0.,T,mx,Pp,np.sqrt(U2/max(cnt,1)),Up
@njit(parallel=True)
def many(n,V,N,UT,fk,TI,AC,T,SR,LG,RG,KS):
    o=np.zeros((n,6))
    for i in prange(n): o[i]=np.array(sim(1000+i,V,N,UT,fk,TI,AC,T,SR,LG,RG,KS))
    return o
import cascade as cs
def table(nl,KC,op,tau,T,heat=2,dT=0.,cap=1.):
    """배치와 산포 12가지의 a(t). op가 0.284보다 작으면 단면을 키운 것으로 보고 전류 밀도를 낮춤"""
    if nl==0: return np.ones((1,2)),0
    JP=float(os.environ.get('JPK','0')) or (228.*(op/.284)**(2/2.455) if op<.284 else 228.);NC=int(os.environ.get('NC','12'))   # JPK 팩 전류 밀도 A/mm2, NC 회로 수
    b=[cs.cascade(nl,KC,op,N=NC,heat=heat,dT0=dT,seed=i,tau=tau,T=T,JP=JP,layer=.0625*(228/JP)**.5/(NC/2),dt=1e-4) for i in range(12)]
    return np.repeat(np.array([q[0] for q in b]),5,axis=1),max(q[1] for q in b)
if __name__=='__main__':
    n=int(os.environ.get('N','300'));UF=float(os.environ.get('UF','.2'));SRM=float(os.environ.get('SRM','1'));SR0=SRM*.25e9*SC*2100/np.sqrt(R*LAM)/150.;out=[];A=np.ones((1,2))
    for k in[int(q) for q in os.environ.get('KS','10,20,30,40,50,60,11,22,33,44,55,66').split(',')]:
        o=many(n,2100.,6,UF*F0_,8,float(k),A,.8,SR0,1e-3,2e-4,1.3);b=o[:,0]>0
        out.append(dict(front=k//10,rear=k%10,RD=RD,MD=MD,TD=TD,UF=UF,SRM=SRM,n=n,fail=int(b.sum()),t_min_ms=float(o[b,1].min()*1e3) if b.any() else None,move=float(o[~b,2].max()*1e3) if (~b).any() else None));print(M,out[-1],flush=True)
    json.dump(out,open('dyn_multi_%d_RD%d_MD%d_TD%g_UF%g_SR%g_k%s.json'%(M,RD,MD,TD,UF,SRM,os.environ.get('KS','all').replace(',','-')),'w'),indent=0)
