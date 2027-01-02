"""드럼과 수조를 잇는 축 둘레의 휨(FEA 강성)을 넣은 동기 회전 응답: 도는 좌표에서 정적 4x4. 드럼 앞 처짐의 자기 증폭과 위험 속도를 본다."""
import numpy as np,sys,io,contextlib,json,math
with contextlib.redirect_stdout(io.StringIO()): import dyn
from spec import *
def run(kr,kt,wet,mu,yu,rpm=1400):
    """kr,kt: 회전체·수조의 휨 강성 N·m/rad"""
    k=1/(1/kr+1/kt); kl=2.5e8; w=rpm*2*math.pi/60; sb=.5125
    ml=wet; rl=.205; R=[(dyn.mr,dyn.cr,dyn.Ir),(ml,np.array([.3,.2735,.44]),np.diag([ml*rl**2/2+ml*.355**2/12,ml*rl**2,ml*rl**2/2+ml*.355**2/12]))]
    m1=sum(a[0] for a in R);c1=sum(a[0]*a[1] for a in R)/m1;I=np.zeros((3,3))
    for a in R: d=a[1]-c1; I=I+a[2]+a[0]*(d@d*np.eye(3)-np.outer(d,d))
    It,Jp=(I[0,0]+I[2,2])/2,I[1,1]; m2,c2=dyn.mt,dyn.ct[1]; I2=(dyn.It[0,0]+dyn.It[2,2])/2; a,b=sb-c1[1],sb-c2
    v=np.array([1,a,-1,-b]); t=np.array([0,1,0,-1]); K=kl*np.outer(v,v)+k*np.outer(t,t); M=np.diag([m1+mu,It-Jp,m2,I2])
    f=mu*R_DR/1000*w*w*np.array([1,yu-c1[1],0,0]); x=np.linalg.solve(K-w*w*M,f); x0=np.linalg.solve(1e9*np.outer(v,v)/4+1e9*np.outer(t,t)-w*w*M,f)
    w2=np.linalg.eigvals(np.linalg.solve(M,K)); w2=np.sort(w2.real); crit=[math.sqrt(q)*60/2/math.pi for q in w2 if q>100]
    rel=lambda s:(x[0]+x[1]*(s-c1[1]))-(x[2]+x[3]*(s-c2)); Mj=k*(x[1]-x[3]); M0=1e9*(x0[1]-x0[3])
    return rel(Y_DF/1000)*1000,rel(Y_DE/1000)*1000,Mj,M0,crit[:2]
if __name__=='__main__':
    kr,kt=[float(q) for q in sys.argv[1:3]]
    for wet in(0,4,16):
        r=run(kr,kt,wet,.25,.116); print('젖은 빨래 %2d kg: 드럼 앞 상대 이동 %.2f mm, 베어링 모멘트 %.0f N·m (단단하면 %.0f), 동기 위험 속도'%(wet,abs(r[0]),abs(r[2]),abs(r[3])),[round(c) for c in r[4]],'rpm')
