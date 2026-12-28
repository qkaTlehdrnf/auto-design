"""이송(T)과 고정(L) 구간 시간 영역 해석: z(위아래), x(간격), phi(롤). 몬테카를로 최종 상태 집계.
제어 1: 벽 코일 143구간(16 m), 위로 올림. 제어 2: 독립 권선, 이상이면 아래로 당기고 L에서는 가까운 차로로 민다."""
import numpy as np, json, os
from numba import njit, prange, set_num_threads
set_num_threads(2)
R=1000.;V=2100.;M=9800.;LE=7.66;G=9.81;S=2.5;MID=1.25;FN=M*V*V/R/1e6;LAM=.196;IR=4000.;KR=5.4*LE  # MN, MNm/rad
m=json.load(open('final_map.json'))
def tab(k,c): 
    s=sorted({d['z']:d[c] for d in m if d['k']==k and d['dx']==0 and d['phi']==0 and d['h']==.025}.items());return np.array([a for a,b in s]),np.array([b for a,b in s])
GZ=np.arange(-1.,1.2501,.01)
def grid(k,c): z,f=tab(k,c);return np.interp(GZ,z,f)
FT,ZT_,MT=grid('T2','Fx'),grid('T2','Fz'),grid('T2','M');FL,ZL,ML=grid('L2','Fx'),grid('L2','Fz'),grid('L2','M')
@njit
def lk(t,z):
    u=(z+1.)/.01
    if u<=0: return t[0]
    i=int(u)
    if i>=len(t)-1: return t[-1]
    return t[i]+(t[i+1]-t[i])*(u-i)
TT=1.1;TR=.12;TL=float(os.environ.get('TL','.43'));TM=.95   # 이송 시간, 홈이 깊어지는 시간, 고정 시간, 들어올림 시간 [s]
BOT=0.;SB=2.6                  # 최종 윤곽은 바깥 모서리를 0.3 m 넓힘. B차로 자연 정지점 2.6 m
@njit
def forces(z,w,tilt):
    """w: 0=T, 1=L. 단위 길이 힘 MN/m -> 합 MN. 대칭 처리"""
    s=1. if z<=MID else -1.; q=z if z<=MID else S-z
    qt=min(q+BOT,MID)
    fx=(1-w)*lk(FT,qt)/1.0+w*lk(FL,q); fz=s*((1-w)*lk(ZT_,qt)+w*lk(ZL,q)); mm=s*((1-w)*lk(MT,qt)+w*lk(ML,q))
    return -fx*LE,fz*LE-FN*tilt,mm*LE
@njit
def run(kind,t0,frac,seed,tilt,rec,hist,cmd,u2ok,WL,UX,FF):
    """kind: 0 정상, 1 제어1 정지(t0), 2 제어1과 2 모두 정지(t0), 3 구간 frac 무작위 고장, 4 지령 t0만큼 늦음,
       5 코일 1/8 소실(t0), 6 소실 + 제어 1, 2 정지, 7 지령 없음, 8 지령 없음 + 전원 없음"""
    np.random.seed(seed); dt=5e-5; N=int((TT+TR+TL)/dt); nd=10
    z=-.02+np.random.normal(0,.01); vz=np.random.normal(0,.05); x=0.;vx=0.;ph=0.;vp=0.;u=0.;ur=0.;ref=0.;rr=0.
    U1=.8;U2=.8;URM=2.5;gain=1+np.random.normal(0,.03);mz=np.random.normal(0,.005)
    seg=np.random.random(400)<frac if kind==3 else np.zeros(400,np.bool_)
    kn=FN/LAM;hx=np.zeros(nd+1);hp=np.zeros(nd+1);gmin=9.;gmax=0.;zmin=9.;zmax=-9.;up=0.;urp=0.;eq0=0.;eqs=0.;evs=0.;latch=0;rough=0.;rv=0.;zm=z;vm=vz
    w0=np.sqrt(kn*1e6/M);wr=np.sqrt(KR*1e6/IR);f1p=0.
    # 구간별로 평형 간격이 50 mm가 되도록 레일면을 맞춤: 차로 중심 기준
    fT=-lk(FT,BOT)*LE; fL=-lk(FL,-.1)*LE
    dly=t0 if kind==4 else 0.
    comm=not(kind==7 or kind==8)
    for i in range(N):
        t=i*dt; w=WL*min(max((t-TT)/TR,0.),1.)
        # 레일 요철(8 m 평균 뒤 약 0.5 mm rms, 상관시간 5 ms)
        rough+= -rough*dt/5e-3+5e-4*np.sqrt(2*dt/5e-3)*np.random.normal()
        loss=0.
        if kind==5 or kind==6: loss=.125*(1-np.exp(-max(t-t0,0)/.3))
        fx,fz,mm=forces(z,w,tilt); nom=(1-w)*fT+w*fL
        gap=.05+x-rough
        Fx=fx*(FN/nom)*np.exp(-(x-rough)/LAM)*(1-loss)
        fz=fz*(1-loss) if fz>0 or True else fz
        # 간격 제어(탑재, 지연 0.5 ms)
        hx[i%(nd+1)]=x-rough; hp[i%(nd+1)]=ph
        e=hx[(i+1)%(nd+1)]; er=hp[(i+1)%(nd+1)]
        if i%20==0:   # 높이에 따른 평형 간격으로 미리 옮김(8 ms 앞을 봄)
            tl=t+.008; wl=WL*min(max((tl-TT)/TR,0.),1.); fa,_,_=forces(zm+vm*.008,wl,tilt); nl=(1-wl)*fT+wl*fL
            eq=FF*LAM*np.log(max(fa/nl,.5)); eqv=(eq-eq0)/1e-3 if i>0 else 0.; eq0=eq; eqs+=(eq-eqs)*.25; evs+=(eqv-evs)*.1
        ref+=(u-(ref+eqs-x)*0.)/kn*dt*8.; ref=min(max(ref,-.03),.03); c=-(kn*3.5*(e-ref-eqs)+2*.8*1.6*w0*M/1e6*(vx-evs)); c=min(max(c,-UX),UX); u+=(c-u)*dt/5e-4
        vx+=(FN-Fx+u)*1e6/M*dt; x+=vx*dt
        rr+=ur/KR*dt*8.; cr=-(KR*3.5*(er-rr)+2*.8*1.6*wr*IR/1e6*vp); cr=min(max(cr,-URM),URM); ur+=(cr-ur)*dt/5e-4
        tq=mm+.42*fz+KR*ph+ur; vp+=tq*1e6/IR*dt; ph+=vp*dt        # +는 불안정 방향으로 정의
        # z 제어: 1 ms 주기 측정(잡음 5 mm, 0.2 m/s)
        if i%20==0: zm=z+np.random.normal(0,.005)+mz; vm=vz+np.random.normal(0,.2)
        a1=1.;a2=1. if u2ok else 0.
        if (kind==1 or kind==2 or kind==6) and t>=t0: a1=0.
        if (kind==2 or kind==6) and t>=t0: a2=0.
        if kind==8: a1=0.;a2=0.
        q=min(max((t-dly)/TM,0.),1.)
        if not comm: q=0.
        zr=SB*q*q*q*(10-15*q+6*q*q); vr=SB*30*q*q*(1-q)**2/TM; ar=SB*(60*q-180*q*q+120*q**3)/TM**2
        if t<dly or not comm: zr=-.02;vr=0.;ar=0.
        f1=(M*(ar+G+400.*(zr-zm)+32.*(vr-vm))/1e6+FN*tilt)
        if t>TT: f1=(M*(400.*(zr-zm)+32.*(vr-vm))/1e6)
        f1=min(max(f1,-U1),U1)*a1*gain
        if seg[int(t*V/16.)]: f1=0.
        # 감시(제어 2): T의 0.75 s 이후 예상 궤도에서 0.35 m 넘게 벗어나면 위로 가는 것을 취소
        if comm and latch==0 and t>.25 and t<TT and abs(zm-SB*(lambda p:p*p*p*(10-15*p+6*p*p))(min(t/TM,1.)))>.30: latch=1
        f2=0.
        if latch==1 and t<=TT+TR*.3:
            f1=0.; f2=M*(G*0+300.*(0.-zm)-34.*vm)/1e6
        elif t>TT+TR*.3 and (latch==1 or abs(zm-zr)>.3):
            tg=-.1 if zm<MID else SB; f1=0.; f2=M*(400.*(tg-zm)-34.*vm)/1e6
            if abs(zm-MID)<.5 and abs(vm)<4.: f2=U2*(1. if zm>MID else -1.)
        f2=min(max(f2,-U2),U2)*a2
        vz+=(fz+f1+f2)*1e6/M*dt-G*dt; z+=vz*dt
        gmin=min(gmin,gap);gmax=max(gmax,gap);zmin=min(zmin,z);zmax=max(zmax,z);up=max(up,abs(u));urp=max(urp,abs(ur));f1p=max(f1p,abs(f1)+abs(f2))
        if rec and i%20==0: hist[i//20,0]=t;hist[i//20,1]=z;hist[i//20,2]=gap;hist[i//20,3]=ph;hist[i//20,4]=f1+f2;hist[i//20,5]=fz
        if gap<.005 or gap>.15 or abs(ph)>.05: return 3.,z,vz,gmin,gmax,zmin,zmax,up,urp,f1p
    # 끝 상태. 우물 안 에너지로 다시 넘어갈 수 있는지: 간단히 가운데까지 거리와 방향으로 판정
    if z<MID-.45 or (z<MID-.1 and vz<-.5): st=0.
    elif abs(z-SB)<.3 and abs(vz)<4.: st=1.
    elif z>MID+.45 or (z>MID+.1 and vz>.5): st=2.   # B차로 안이지만 크게 흔들림
    else: st=4.                                       # 가운데 부근 = 미결정
    return st,z,vz,gmin,gmax,zmin,zmax,up,urp,f1p
@njit(parallel=True)
def mc(n,kind,ta,tb,frac,tilt,u2ok,seed,WL=.6,UX=4.,FF=1.):
    o=np.zeros((n,11)); h=np.zeros((1,6))
    for k in prange(n):
        t0=ta+(tb-ta)*(k+.5)/n
        r=run(kind,t0,frac,seed+k,tilt,False,h,True,u2ok,WL,UX,FF)
        o[k,0]=t0
        for q in range(10): o[k,q+1]=r[q]
    return o
NM={0:'A',1:'B',2:'B(크게 흔들림)',3:'레일 접촉/이탈',4:'가운데'}
def summ(o):
    n=len(o); d={v:int((o[:,1]==k).sum()) for k,v in NM.items()}
    d.update(n=n,gap_min_mm=float(np.percentile(o[:,4],.1)*1e3),gap_max_mm=float(o[:,5].max()*1e3),z_min_m=float(o[:,6].min()),z_max_m=float(o[:,7].max()),u_peak_MN=float(o[:,8].max()),roll_peak_MNm=float(o[:,9].max()),z_force_peak_MN=float(o[:,10].max()));return d
if __name__=='__main__':
    TI=np.radians(.1); out={}
    C=[('정상',0,0,0,0,True,4000),('지령 없음',7,0,0,0,True,4000),('지령 없음, 벽 코일 전원 없음',8,0,0,0,True,4000),
       ('제어1 정지(임의 시각)',1,0,TT+TR+.1,0,True,10000),('제어1, 2 모두 정지',2,0,TT+TR+.1,0,True,10000),
       ('구간 1% 고장',3,0,0,.01,True,4000),('구간 5% 고장',3,0,0,.05,True,4000),('구간 20% 고장',3,0,0,.2,True,4000),('구간 50% 고장',3,0,0,.5,True,4000),
       ('지령 늦음 0~0.6 s',4,0,.6,0,True,10000),('지령 늦음 + 제어2 없음',4,0,.6,0,False,10000),
       ('코일 1/8 소실',5,0,1.3,0,True,6000),('코일 1/8 소실 + 제어 모두 정지',6,0,1.3,0,True,10000)]
    import time;t=time.time()
    for nm,k,a,b,f,u2,n in C:
        o=mc(n,k,a,b,f,TI,u2,1); out[nm]=summ(o); bad=o[(o[:,1]>=3)]
        if len(bad): out[nm]['bad_t0']=[float(bad[:,0].min()),float(bad[:,0].max())];out[nm]['bad_z']=[float(bad[:,2].min()),float(bad[:,2].max())]
        print(nm,out[nm],round(time.time()-t),flush=True)
    json.dump(out,open('dyn.json','w'),indent=1,ensure_ascii=False)
