"""꺼진 회로의 열 번짐: 층(12) x 길이 2D. 뜨거운 구간 길이 L0, 층 사이 완충(고체 질소) 유무.
한 층 = REBCO 묶음(구리 비율 0.4, 평균 비열은 구리로 근사, 길이 방향 전도는 구리 몫). 가정은 quench.py 와 같음."""
import numpy as np,sys
sys.path.insert(0,'/mnt/project-files/spin-launch/r4')
from quench import Tg,cg,Hg,T_,RH,TS
K_=np.interp(Tg,[20,30,40,50,70,100,200,500],[1500,1300,1000,800,500,450,400,380])   # RRR 100 안팎 구리 W/mK [일반 자료값]
rN=950.;TN=Tg;cN=np.interp(TN,[20,30,35,35.6,36.6,37,40,60,63,200],[740,1200,1600,1600,1340,1340,1350,1630,2000,1100])*rN
cN=cN+np.where((TN>35.1)&(TN<36.1),8170*rN/1.0,0)+np.where((TN>62.6)&(TN<63.6),25700*rN/1.0,0);HN=np.r_[0,np.cumsum((cN[1:]+cN[:-1])/2*np.diff(TN))]
JP=185e6
def run(td,L0,KC=.9,tau=.1,cu=.4,ins=1e-3,sn=0.,op=.31,s=1.14,Tend=140.,nx=60,T0=31.,kins=.15,ksn=.25,foam=0.,N=24):
    """ins: 층 사이 절연 전체, sn: 고체 질소 두께(절연 가운데). 반환: 이웃 최고 K, 한계 K, 뜨거운 점 K"""
    M=KC*np.ones((N,N))+(1-KC)*np.eye(N);le=float(M[0,0]-M[0,1:]@np.linalg.solve(M[1:,1:],M[1:,0]))
    lay=.0694/12;nl=12;Lx=max(2.,L0*1.5+1.);x=(np.linspace(0,1,nx+1)**2)*Lx;dx=np.diff(x);xc=(x[1:]+x[:-1])/2;dc=np.diff(xc)
    H=np.full((nl,nx),np.interp(20.,Tg,Hg));HS=np.full((nl-1,nx),np.interp(20.,TN,HN)) if sn else None;hot=xc<max(L0/2,xc[0]+1e-9);H[5,hot]=np.interp(45.,Tg,Hg)
    # 1) 발열(감지 지연 + 덤프): 전도보다 빠르므로 뜨거운 층만
    i=1.;t=0;h=H[5].copy();dt=5e-4
    while i>.02:
        T=np.interp(h,Hg,Tg);nz=hot;h+=np.where(nz&(T<499),np.interp(T,T_,RH)*(i*JP/cu)**2*cu*dt,0)
        if t>=td:i*=1-dt/(tau*le)
        t+=dt
    H[5]=h;Thot=float(np.interp(h,Hg,Tg).max())
    # 남은 회로는 자기장이 바뀌며 상한 31 K 까지 데워짐(r4/cascade 상한), 뜨거운 구간 밖 꺼진 층도 31 K
    H=np.maximum(H,np.interp(T0,Tg,Hg))
    if sn:HS[:]=np.interp(T0,TN,HN)
    lim=20+TS*np.log(.9/op/s);mx=0;tx=None;t=0
    Cmin=6.5*8960.*lay;G=kins/ins if not sn else 1/(ins/2/kins+sn/2/(ksn+foam))
    dt=.2*min((dx.min()**2)*cg.min()/(1500*cu) if 0 else 1e9,cN.min()*sn/(2*G) if sn else 1e9,np.interp(T0,Tg,cg)*lay/(2*G));dt=min(dt,.05)
    from scipy.linalg import solve_banded
    while t<Tend:
        T=np.interp(H,Hg,Tg);C=np.interp(T,Tg,cg)
        # 길이 방향 음해법
        k=np.interp(T,Tg,K_)*cu
        for m in range(nl):
            kf=(k[m,1:]+k[m,:-1])/2/dc;a=np.zeros(nx);b=np.zeros(nx);a[1:]=kf;b[:-1]=kf;c_=C[m]*dx/dt;ab=np.zeros((3,nx));ab[1]=c_+a+b;ab[0,1:]=-b[:-1];ab[2,:-1]=-a[1:];Tn=solve_banded((1,1),ab,c_*T[m]);H[m]+=C[m]*(Tn-T[m])
        T=np.interp(H,Hg,Tg)
        if sn:
            S=np.interp(HS,HN,TN);q1=G*(T[:-1]-S);q2=G*(S-T[1:]);H[:-1]-=q1*dt/lay;H[1:]+=q2*dt/lay;HS+=(q1-q2)*dt/sn
        else:q=G*(T[:-1]-T[1:]);H[:-1]-=q*dt/lay;H[1:]+=q*dt/lay
        t+=dt;v=float(np.interp(max(H[4].max(),H[6].max()),Hg,Tg));mx=max(mx,v)
        if tx is None and v>lim:tx=t
    return Thot,mx,lim,tx
if __name__=='__main__':
    for KC in(.9,.3):
        for lab,kw in(('절연 1 mm(지금)',dict(ins=1e-3)),('절연 1 + 고체 질소 1.4 mm',dict(ins=1e-3,sn=1.4e-3))):
            for L0 in(.02,.1,.3,8.):
                o=[]
                for td in(.05,.1,.15,.2,.3):
                    Th,mx,lim,tx=run(td,L0,KC=KC,**kw);o.append('td%.2f %3.0fK>%2.0fK%s'%(td,Th,mx,'' if tx is None else ' 넘음%.1fs'%tx))
                print('KC%.1f %s L0 %.2f m 한계 %.0f K | '%(KC,lab,L0,lim)+' | '.join(o),flush=True)
