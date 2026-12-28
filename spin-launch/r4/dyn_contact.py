"""비상 레일 접촉: 접근 속도, 접촉력, 링크 하중. 두 물체(요람+발사체, 저온 코일 상자)를 링크 스프링으로 이은 평면 모델. SI.
x는 바깥쪽이 +. 바깥 비상 레일은 어깨에서 25 mm(CAD catch_rail), 안쪽은 멈춤 띠와 22 mm(CAD inner_stops, runner_strips), 저온용기와 자석 레일은 65 mm.
환경 변수 ZR: 레일 감쇠비(sqrt(K M) 기준), XO, XC: 바깥, 안쪽 비상 레일 틈(m). XC=9면 안쪽 레일 없음
제어기, 요철, 센서 지연, 자석 힘은 dyn_linkload.py와 같다. 제어력은 요람에 준다.
고장: 5 제어 전원 전체 상실, 6 안쪽으로 붙은 채널을 0.3 s 뒤 그냥 끊음, 8 바깥으로 붙은 채널을 0.3 s 뒤 그냥 끊음
사용: M=12960 R=3200 NT=4 python3 dyn_contact.py   (경사면의 위아래 힘과 롤, 마찰, 레일의 질량은 빠짐)"""
import numpy as np, os, json, sys
from numba import njit, prange
import dyn_linkload as d
M,R=d.M,d.R; F0=d.F0_; SC=d.SC; LAM=d.LAM; KI=d.KI; LS=d.LS; AG=d.AG; A_,A2=d._A,d._A2; XO=float(os.environ.get('XO','.025')); XC=float(os.environ.get('XC','.022')); XI=.065; FB=.28
@njit
def sim(seed,V,UT,fk,TI,T,SR,LG,RG,KS,KR,ZR,KL,RIN):
    np.random.seed(seed); N=6; dt=1e-5; FC=M*V*V/R; ac=V*V/R; mb=FB*M; mc=M-mb
    J=71e3*M/11130.*(1+.2*(2*np.random.rand()-1)); Jb=mb*64./12; Jc=J-Jb; ys=(np.arange(8)+.5)-4
    ub=UT/2/N; x=np.zeros(2); x[:]=5e-4*np.random.randn(); v=np.zeros(2); p=np.zeros(2); w=np.zeros(2)  # 0 요람, 1 상자
    act=np.zeros((2,N)); sr=SR/2/N*dt; ie=np.zeros(2); nd=50; B=np.zeros((nd+1,4)); t0=.15+.05*np.random.rand(); n=int((t0+T)/dt); nh=int(8./(V*dt))+3; H=np.zeros(nh)
    ar=np.exp(-V*dt/5.); ea=np.sqrt(1-ar*ar); cor=1+.03*np.random.randn(); b0=FC*(cor-1)/2; r=np.zeros(4)
    for h in range(2):
        ie[h]=-b0/KI
        for q in range(N): act[h,q]=b0/N
    T0=(FC*cor-mb*ac)/8; kl=KL/8; cl=2*.02*np.sqrt(KL*mb)/8; kr=KR/8; cr=2*ZR*np.sqrt(KR*M)/8
    vo=0.; to=-1.; Fo=0.; Fu=0.; Lm=0.; Lu=0.; Lmin=9.; vi=0.; ti=-1.; mxo=0.; Fi=0.; imp=0.; te=0.
    for k in range(n):
        t=k*dt; H[k%nh]=H[(k-1)%nh]*ar+RG*ea*np.random.randn(); gm=0.
        for j in range(8):
            lag=int((4-ys[j])/(V*dt)); gm+=(x[1]-p[1]*ys[j]-(H[(k-lag)%nh] if lag<=k else 0.))/8
        a=min(1+AG*gm,1.25); q0=np.interp(a,A_,A2); f0=0.;f1=0.;m0=0.;m1=0.;Ct=0.;Lt=0.;hi=False
        for j in range(8):
            lag=int((4-ys[j])/(V*dt)); y=ys[j]; g=x[1]-p[1]*y-(H[(k-lag)%nh] if lag<=k else 0.); f=-FC/8*cor*q0*np.exp(-g/LAM)
            xc=x[0]-p[0]*y; vc=v[0]-w[0]*y; L=max(T0+kl*(xc-x[1]+p[1]*y)+cl*(vc-v[1]+w[1]*y),0.)
            C=0.
            if xc>XO:
                if to<0: to=t-t0; vo=vc
                C=max(kr*(xc-XO)+cr*vc,0.); mxo=max(mxo,xc-XO)
            if xc<-XC:
                if to<0: to=t-t0; vo=vc
                C=min(kr*(xc+XC)+cr*vc,0.); mxo=max(mxo,-xc-XC); Fi=max(Fi,-C*8)
            if g<-XI: hi=True; vi=max(vi,-(v[1]-w[1]*y))
            f1+=f+L; m1-=y*(f+L); f0+=-L-C; m0-=y*(-L-C); Ct+=C; Fu=max(Fu,C*8); Lt+=L
            if t>.05: Lu=max(Lu,L/T0); Lmin=min(Lmin,L/T0)
        Fo=max(Fo,abs(Ct)); imp+=abs(Ct)*dt
        if max(abs(x[1]-4*p[1]),abs(x[1]+4*p[1]))>.006: te=t-t0
        if t>.05: Lm=max(Lm,Lt/(8*T0))
        if hi: ti=t-t0; break                      # 안쪽 자석 레일에 닿으면 계산을 끝냄
        i0=k%(nd+1); B[i0,0]=x[1]-p[1]*LS+1e-4*np.random.randn(); B[i0,1]=x[1]+p[1]*LS+1e-4*np.random.randn(); B[i0,2]=v[1]-w[1]*LS+.02*np.random.randn(); B[i0,3]=v[1]+w[1]*LS+.02*np.random.randn()
        for q in range(4): r[q]=B[(k+1)%(nd+1),q] if k>nd else 0.
        for h in range(2):
            ie[h]+=r[h]*dt; lim=UT/2/KI; ie[h]=min(max(ie[h],-lim),lim); tot=0.
            c=-KS*265e6*SC*.166/LAM*r[h]-np.sqrt(KS)*1.35e6*SC*np.sqrt(.166/LAM*1200./R)*np.sqrt(M/11130./SC*R/1200.)*r[2+h]-KI*ie[h]
            for m in range(N):
                u=min(max(c/N,-ub),ub)
                if h==0 and m==0 and fk>5 and t>=t0:
                    if t<t0+TI: u=-ub if fk==6 else ub
                    else: act[h,m]*=1-dt/1e-3; tot+=act[h,m]; continue
                if fk==5 and t>=t0: u=0.
                act[h,m]+=min(max(dt/LG*(u-act[h,m]),-sr),sr); tot+=act[h,m]
            f0+=tot; m0+=(-LS*tot if h==0 else LS*tot)
        v[0]+=(mc*ac+f0)/mc*dt; v[1]+=(mb*ac+f1)/mb*dt; w[0]+=m0/Jc*dt; w[1]+=m1/Jb*dt
        for q in range(2): x[q]+=v[q]*dt; p[q]+=w[q]*dt
    return np.array([to,vo,Fo,Fu,Lm,Lu,Lmin,ti,vi,mxo,Fi,imp/T,te])
@njit(parallel=True)
def many(n,V,UT,fk,TI,T,SR,LG,RG,KS,KR,ZR,KL):
    o=np.zeros((n,13))
    for i in prange(n): o[i]=sim(1000+i,V,UT,fk,TI,T,SR,LG,RG,KS,KR,ZR,KL,0.)
    return o
if __name__=='__main__':
    ZR=float(os.environ.get('ZR','.05')); n=int(os.environ.get('N','300')); w=2100/np.sqrt(R*LAM)/150.; SR0=.25e9*SC*w; KL=float(os.environ.get('KL','.95'))*F0*1e3; out=[]  # KL: 링크 전체 강성(F0 17.9 MN에서 17 GN/m)
    for fk,TI in((9,9.),(5,9.),(6,.3),(8,.3)):
        for KR in((3e9,) if fk==9 else [float(q)*1e9 for q in os.environ.get('KRS','.3,1,3,10').split(',')]):
            o=many(n,2100.,.2*F0,fk,TI,.8,SR0,1e-3,2e-4,1.3,KR,ZR,KL); b=o[:,0]>=0; c=o[:,7]>=0
            mx=lambda a:float(a.max()) if len(a) else 0.
            z=dict(M=M,fk=fk,KR=KR,n=n,out=int(b.sum()),inn=int(c.sum()),inn_only=int((c&~b).sum()),v_out=mx(abs(o[b,1])),v_med=float(np.median(abs(o[b,1]))) if b.any() else 0,Fc=mx(o[:,2])/1e6,Fc_F=mx(o[:,2])/F0,Fc_unit_F=mx(o[:,3])/F0,link=mx(o[:,4]),link_end=mx(o[:,5]),link_min=float(o[:,6].min()),v_in=mx(o[:,8]),t_first=float(np.where(b,o[:,0],9).min()),t_in=float(np.where(c,o[:,7],9).min()),crush_mm=mx(o[:,9])*1e3,Fmean_F=mx(o[:,11])/F0,settled=int((o[:,12]<.6).sum()))
            z=dict(XO=XO,XC=XC,ZR=ZR,**z)
            out.append(z); print(' '.join(f'{k}={v:.3g}' if isinstance(v,float) else f'{k}={v}' for k,v in z.items()),flush=True)
    json.dump(out,open('dyn_contact_%d_%g_%g_z%g.json'%(M,XO*1e3,XC*1e3,ZR),'w'),indent=0)
