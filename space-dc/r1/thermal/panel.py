"""방열판 상세: 요소별 환경열 + 암모니아 유동 행진(뜨거운 쪽 x=-1 -> 찬 쪽 x=-7). 공급온도 42C를 맞추는 최대 방열량"""
import sys,numpy as np
sys.path.insert(0,'../calc'); import params as P
import os
Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'radmap.npz')); F,S,xs,ys,th,ph=[Z[k] for k in ('F','S','xs','ys','th','ph')]
dx=xs[1]-xs[0]; dA=dx*dx
def env(Tarr,qE=237.,alb=25.,Tb=230.,alpha=P.ALPHA_R):
    ir=F[...,0]*P.EPS_B*P.SB*Tarr**4+F[...,1]*P.SB*Tb**4+F[...,2]*qE
    return P.EPS_R*ir.sum(0)+alpha*F[0,...,2]*alb
def sunmap(theta,phi,alpha=P.ALPHA_R):
    a=np.argmin(abs(th-theta)); b=np.argmin(abs(ph-phi%(2*np.pi)))
    return alpha*P.S0*abs(np.sin(theta)*np.sin(phi))*S[a,b]
def march(Tin,mdot,E,eta,R=.003,cp=4950.):
    """Tin: 전 줄 입구(K), mdot: 날개 하나 전체"""
    T=np.full(len(ys),Tin); ms=mdot/len(ys); Tm=np.zeros_like(E)
    for i in range(len(xs))[::-1]:
        q=700.
        for _ in range(8):
            Tb=T-q*R; q=eta*(2*P.EPS_R*P.SB*Tb**4-E[i])
        Tm[i]=Tb; T=T-q*dA/(ms*cp)
    return T.mean(),Tm
def capacity(E,Tsup=315.15,mdot=1.45,eta=.9255,A=1.):
    lo,hi=Tsup,Tsup+80
    for _ in range(40):
        m=(lo+hi)/2; To,Tm=march(m,mdot,E,eta)
        if To<Tsup: lo=m
        else: hi=m
    return 2*mdot*4950.*(m-Tsup),m,Tm
if __name__=='__main__':
    import json; out={}
    base=env(317.); print('환경 흡수(양면합) 평균 W/m2',base.mean().round(1),'최대',base.max().round(1))
    phs=np.radians(np.arange(5,360,10.))
    def orbavg(t): return np.mean([sunmap(t,p) for p in ph],0) if t>0 else 0*base
    for name,Ta,t,qE,al,eta,md in [('공칭 (수직 입사)',317.,0,237,.18,.9255,1.45),('최악 (31도, 지구복사 260, 5년)',313.,np.radians(30),260,.22,.9255,1.45),('한 루프 고장 (핀 간격 2배, 유량 절반)',317.,0,237,.18,.748,.80)]:
        E=env(Ta,qE,alpha=al)+orbavg(t)*al/.18
        Q,Ti,Tm=capacity(E,mdot=md,eta=eta); out[name]=dict(Q_kW=Q/1e3,W_m2=Q/P.A_RAD,T_in_C=Ti-273.15,env=E.mean())
        print(name,{k:round(v,1) for k,v in out[name].items()})
        if '공칭' in name: np.savez('panel_nominal.npz',E=E,Tm=Tm)
    json.dump(out,open('panel.json','w'),ensure_ascii=False,indent=1)
