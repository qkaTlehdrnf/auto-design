"""급수 밸브가 붙어 물이 끝까지 찬 고장: 매달린 묶음의 정지 자세 (6자유도, 마찰 무시). 스프링 2, 댐퍼 안 멈춤 4 (30 mm 에서 닿아 34 mm 근처에서 섬: 고무 k), 문 고무. -> cad/poses_full.json, full.json"""
import json,numpy as np,sys
from scipy.optimize import fsolve
import dyn as d
from spec import *
E_m=d.mt+d.mr; E_c=(d.mt*d.ct+d.mr*d.cr)/E_m; g=9.81
L=np.linalg.norm(d.SPB-d.SPT,axis=1); u=(d.SPB-d.SPT)/L[:,None]; L0=L-E_m*g/2/u[:,2]/K_SPR
LD=np.linalg.norm(d.DB-d.DT,axis=1)
def sol(add,yadd,k2,ks=K_SPR,s0=.030,cloth=0.,zadd=.40):
    """add: 물+빨래 kg, yadd 그 무게 중심 y (m), k2 안 멈춤 고무 N/m (30 mm 뒤), s0 닿는 길이"""
    def F(x,out=False):
        t,th=x[:3],x[3:]; Fs=np.zeros(3); N=np.zeros(3); fd=[]
        f=np.array([0,0,-E_m*g]); Fs+=f
        c=np.array([.3,yadd,zadd]); r=c-E_c; f=np.array([0,0,-add*g]); rr=r+np.cross(th,r); Fs+=f; N+=np.cross(rr,f)
        for j in range(2):
            r=d.SPT[j]-E_c; p=d.SPT[j]+t+np.cross(th,r); q=d.SPB[j]-p; l=np.linalg.norm(q); f=ks*(l-L0[j])*q/l; Fs+=f; N+=np.cross(r+np.cross(th,r),f)
        for j in range(4):
            r=d.DT[j]-E_c; p=d.DT[j]+t+np.cross(th,r); q=d.DB[j]-p; l=np.linalg.norm(q); e=LD[j]-l-s0; a=k2*max(e,0)+2.*(LD[j]-l); f=-a*q/l; Fs+=f; N+=np.cross(r+np.cross(th,r),f); fd.append((a,(LD[j]-l)*1e3))
        r=np.array([.3,.05,.44])-E_c; q=t+np.cross(th,r); f=-np.array([1500.,3000.,1500.])*q; Fs+=f; N+=np.cross(r,f)
        return fd if out else np.r_[Fs,N*3]
    best=None
    for x0 in [np.r_[0,0,z,a,b,0] for z in (-.034,-.02,-.05,-.031) for a in (0,-.005,-.01,.005) for b in (0,.02,.04)]:
        x,i,ok,_=fsolve(F,x0,full_output=True,xtol=1e-12)
        if ok==1 and np.abs(F(x)).max()<1e-3 and (best is None or np.abs(x[3:]).max()<np.abs(best[3:]).max()): best=x
    x=best; P=[(x[:3]+np.cross(x[3:],p-E_c))*1e3 for p in d.PTS]; return x,F(x,True),P
if __name__=='__main__':
    R={};Q=[]
    for nm,a in {'물 87 kg (water.py), 중심 y 0.2745':(87,.2745,7.25e4),'물 87 + 빨래 더함 3 kg 뒤 0.35':(90,.277,7.25e4),'멈춤 고무 반':(87,.2745,3.6e4),'스프링 -10 %':(87,.2745,7.25e4,7200.),'물 중심 5 mm 앞':(87,.2695,7.25e4),'물 중심 5 mm 뒤':(87,.2795,7.25e4),'스프링 -10 %, 멈춤 반, 5 mm 뒤':(87,.2795,3.6e4,7200.)}.items():
        x,fd,P=sol(*a); R[nm]=dict(t_mm=[round(float(v)*1e3,1) for v in x[:3]],rot_mrad=[round(float(v)*1e3,1) for v in x[3:]],댐퍼_N_mm=[[round(p),round(float(q),1)] for p,q in fd],앞입=[round(float(v),1) for v in P[5]],축끝=[round(float(v),1) for v in P[6]]); print(nm,R[nm]); Q.append((nm,0.,np.array(P).tolist()))
    json.dump(dict(pts=(d.PTS*1000).tolist(),poses=Q),open(d.H0+'/cad/poses_full.json','w')); json.dump(R,open(d.H0+'/full.json','w'),ensure_ascii=False,indent=1)

    for y in np.arange(.28,.32,.0025):
        try: x=sol(87,float(y),7.25e4)[0]
        except TypeError: x=None
        if x is None or abs(x[3])>.06: print('넘어가기 시작하는 물 중심 y',round(float(y),4)); break
