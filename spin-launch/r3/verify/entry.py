"""구역 경계: 표준 A 레일(높이 2 m, 0.4 m)에서 이송 구간 높은 레일로 들어갈 때 인력 계단. 간격과 요."""
import numpy as np, json
from numba import njit
m=10974.;V=2100.;FC=m*V*V/1200.;KX=240e6;NS=16;ys=(np.arange(NS)+.5)/NS*8-4
@njit(cache=True)
def go(seed,step,Lt,ff,cap):
    np.random.seed(seed);dt=5e-5;Izz=71e3*(1+.2*(2*np.random.rand()-1));x=5e-4*np.random.randn();vx=0.;p=0.;w=0.;act=np.zeros(2);buf=np.zeros((11,4));mx=0.;s=-8.;k=0;ie=np.zeros(2);mn=0.
    while s<Lt+250.:
        F=0.;M=0.;af=0.
        for j in range(NS):
            u=s+ys[j]; a=(0. if u<0 else (1. if u>=Lt else u/Lt)) if Lt>0 else (0. if u<0 else 1.)
            q=(-FC*(1+step*a)+KX*(x-p*ys[j]))/NS; F+=q;M+=-ys[j]*q; af+=a*step/NS
        r=buf[(k+1)%11]
        for h in range(2):
            ie[h]+=r[h]*dt; c=-265e6*r[h]-1.35e6*r[2+h]-3e9*ie[h]+ff*af*FC/2; c=min(max(c,-cap/2),cap/2); act[h]+=dt/(dt+3e-4)*(c-act[h])
        buf[k%11]=np.array([x-2.7*p,x+2.7*p,vx-2.7*w,vx+2.7*w]); M+=-(act[0]-act[1])*2.7
        vx+=(FC+F+act[0]+act[1])/m*dt; w+=M/Izz*dt; x+=vx*dt;p+=w*dt;s+=V*dt;k+=1
        mx=max(mx,x+4*abs(p));mn=min(mn,x-4*abs(p))
        if abs(x)>.07: break
    return mx,mn
if __name__=='__main__':
    o={}
    for step in(.101,-.101):
      for Lt in(0.,50.,100.):
        for ff in(0.,.9):
            a=np.array([go(i,step,Lt,ff,8e6) for i in range(500)]); k='step%+.0f%% L%g ff%g'%(step*100,Lt,ff); o[k]=dict(max_mm=a[:,0].max()*1e3,min_mm=a[:,1].min()*1e3); print(k,o[k])
    json.dump(o,open('entry.json','w'),indent=1,default=float)
