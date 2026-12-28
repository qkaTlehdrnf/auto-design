"""B 분기 완화구간: 레일 힘이 a(s)로 줄고 레일 곡률이 kappa(s)로 줄어듦. 그 뒤 150 m 자유 비행. x(경로 기준), 요, z."""
import numpy as np, json
from numba import njit
m=10974.;V=2100.;R=1200.;f0=m*V*V/R/7.66*7.66/8.; KX=200e6; NS=16; ys=(np.arange(NS)+.5)/NS*8-4
@njit(cache=True)
def run(seed,L,mis,late,vz0,quiet):
    np.random.seed(seed); dt=5e-5; Izz=71e3*(1+.2*(2*np.random.rand()-1))
    x=1e-3*np.random.randn();vx=.03*np.random.randn();ps=0.;w=.005*np.random.randn();z=0.;vz=vz0
    g=1+mis*np.random.randn(); e=0.; se=0.; ph=2*np.pi*np.random.rand(); lam=40+60*np.random.rand(); act=np.zeros(2); buf=np.zeros((11,4)); k=0; s=-20.; heading=0.; xm=0.
    off=late*np.random.randn()
    while s<L+4.:
        kap=lambda u: (1. if u<0 else (0. if u>=L else 1-u/L)) if L>0 else (1. if u<0 else 0.)
        ks=kap(s)/R if L>0 else (1/R if s<0 else 0.)
        F=0.;M=0.;am=0.
        for j in range(NS):
            u=s+ys[j]; a=kap(u+off) if L>0 else (1. if u<0 else 0.)
            if a>0.: a=min(1.,max(0.,a*g+mis*np.sin(2*np.pi*u/lam+ph)*min(1.,a*4)*(1 if u>0 else 0)))
            gx=x-ps*ys[j]; q=(-f0*a+KX/8*a*gx)*8./NS; F+=q; M+=-ys[j]*q; am+=a/NS
        r=buf[(k+1)%11]; ref=-m*V*V*ks
        Kp=265e6;Kd=1.35e6
        for h in range(2):
            c=-Kp*r[h]-Kd*r[2+h]; lim=4e6*am; c=min(max(c,-lim),lim); act[h]+=dt/(dt+3e-4)*(c-act[h])
            act[h]=min(max(act[h],-lim),lim)
        buf[k%11]=np.array([x-2.7*ps,x+2.7*ps,vx-2.7*w,vx+2.7*w])
        M+=-(act[0]-act[1])*2.7
        # 경로 각속도 V*kappa는 안쪽으로 줄어듦: 상대 요에 +V*V*dk/ds (바깥 회전이 필요)
        dk=(-1/R/L if (0<=s<L) else 0.) if L>0 else 0.
        ax=V*V*ks+(F+act[0]+act[1])/m; aw=M/Izz-V*V*dk
        # M 부호: psi>0이면 앞이 안쪽. 경로는 안쪽으로 굽으므로 상대 요각속도 = 절대 - V*kappa
        vx+=ax*dt; w+=aw*dt; x+=vx*dt; ps+=w*dt; s+=V*dt; k+=1; xm=max(xm,abs(x)+4*abs(ps))
        if L==0. and s>=0. and heading==0.:  # 끊긴 레일: 경로가 직선으로 바뀜
            w+=V/R; heading=1.
    T=150./V
    return np.array([x+vx*T,ps+w*T,w,abs(x+vx*T)+6.3*abs(ps+w*T),xm,vx,z+vz0*T-.5*9.81*T*T])
if __name__=='__main__':
    o={}
    for L in(0.,50.,100.,150.,300.):
        for mis in (.015,.03,.05):
            a=np.array([run(i,L,mis,0.,0.,0) for i in range(2000)]); bad=(a[:,4]>.045)
            o['L%g_err%g'%(L,mis*100)]=d=dict(offset_p99_mm=np.percentile(abs(a[:,0]),99)*1e3,offset_mean_mm=a[:,0].mean()*1e3,yaw_p99_mrad=np.percentile(abs(a[:,1]),99)*1e3,rate_mean=a[:,2].mean(),rate_p99=np.percentile(abs(a[:,2]),99),nose_p99_mm=np.percentile(a[:,3],99)*1e3,nose_max_mm=a[:,3].max()*1e3,rail_end_move_max_mm=a[:,4].max()*1e3,fail=int(bad.sum()),n=2000)
            print('L%g err%g'%(L,mis*100),{k:round(float(v),3) for k,v in d.items()})
    json.dump(o,open('branch.json','w'),indent=1,default=float)
