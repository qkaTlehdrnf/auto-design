# 움직이는 모터 3상 + 접지 선의 고리: 모터 쪽 클립 M (뒤 흔들 고리 위) ~ 고정 클립 F (뒤 기둥 뒷면). 평면 (x, z), 길이 고정, 굽힘 에너지 최소 모양
import numpy as np, math
from scipy.optimize import minimize
HM=np.array([575.,140.]); M0=np.array([520.,150.]); F=np.array([572.,88.])
def rot(p,a): c,s=math.cos(a),math.sin(a); d=p-HM; return HM+np.array([c*d[0]-s*d[1], s*d[0]+c*d[1]])
def shape(L,a,n=40,mdir=(0.,-1.),fdir=(1.,0.)):
    M=rot(M0,a); md=np.array(mdir); c,s=math.cos(a),math.sin(a); md=np.array([c*md[0]-s*md[1],s*md[0]+c*md[1]]); h=L/n
    t0=math.atan2(md[1],md[0]); t1=math.atan2(fdir[1],fdir[0]); t=np.linspace(t0,t1,n)
    def pts(t): return M+np.vstack([[0,0],np.cumsum(h*np.c_[np.cos(t),np.sin(t)],0)])
    E=lambda t: np.sum(np.diff(np.r_[t0,t,t1])**2)
    r=minimize(E,t,constraints=dict(type='eq',fun=lambda t:pts(t)[-1]-F),method='SLSQP',options=dict(maxiter=500))
    k=np.abs(np.diff(np.r_[t0,r.x,t1]))/h; p=pts(r.x); return r.success,1/k.max(),p
if __name__=="__main__":
    for L in (115,125,135,145,155,170):
        o=[]
        for a in (-14.5,0,14.5):
            ok,R,p=shape(L,math.radians(a)); o.append((ok,round(R),round(p[:,1].min()),round(p[:,0].min()), round(np.linalg.norm(p[0]-F))))
        print(L,o)
