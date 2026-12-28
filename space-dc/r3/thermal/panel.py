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
def march(Tin,mdot,E,eta,R=P.R_HP,cp=4950.):
    """헤더1(x -4..-1) 뿌리->끝, 헤더2(x -7..-4) 끝->뿌리. 히트파이프 줄은 x 방향 등온"""
    hot=xs>-4; Tm=np.zeros_like(E); T=Tin; w=3.0*dx*.98
    for half,order in ((hot,range(len(ys))),(~hot,range(len(ys))[::-1])):
        for j in order:
            e=E[half,j].mean(); q=650.
            for _ in range(8): Tb=T-q*R; q=eta*(2*P.EPS_R*P.SB*Tb**4-e)
            Tm[half,j]=Tb; T-=q*w/(mdot*cp)
    return T,Tm
def capacity(E,Tsup=315.15,mdot=1.45,eta=.9255,R=P.R_HP):
    lo,hi=Tsup,Tsup+80
    for _ in range(40):
        m=(lo+hi)/2; To,Tm=march(m,mdot,E,eta,R)
        if To<Tsup: lo=m
        else: hi=m
    return 2*mdot*4950.*(m-Tsup),m,Tm
if __name__=='__main__':
    import json; out={}
    base=env(317.); print('환경 흡수(양면합) 평균 W/m2',base.mean().round(1),'최대',base.max().round(1))
    phs=np.radians(np.arange(5,360,10.))
    def orbavg(t): return np.mean([sunmap(t,p) for p in ph],0) if t>0 else 0*base
    W=dict(Ta=313.,t=np.radians(30),qE=260,al=.22); N=dict(Ta=317.,t=0,qE=237,al=.18)
    for name,c,k in [('공칭 (수직 입사)',N,{}),('최악 (31도, 지구복사 260, 5년)',W,{}),('한 루프 고장, 공칭',N,dict(mdot=1.25,R=P.R_HP+.0055)),('한 루프 고장, 최악',W,dict(mdot=1.25,R=P.R_HP+.0055)),('히트파이프 5% 상실, 최악',W,dict(eta=.9255*.95)),('열저항 0.018로 나쁠 때, 최악',W,dict(R=.018))]:
        E=env(c['Ta'],c['qE'],alpha=c['al'])+orbavg(c['t'])*c['al']/.18*1.033
        Q,Ti,Tm=capacity(E,**k); it=(Q-(P.P_PUMP1 if '루프' in name else P.P_PUMP)-P.P_BUS)*P.ETA_CONV
        out[name]=dict(Q_kW=Q/1e3,W_m2=Q/P.A_RAD,T_in_C=Ti-273.15,env=float(E.mean()),IT_limit_kW=it/1e3)
        print(name,{a:round(v,1) for a,v in out[name].items()})
        if name.startswith('공칭'): np.savez('panel_nominal.npz',E=E,Tm=Tm)
    json.dump(out,open('panel.json','w'),ensure_ascii=False,indent=1)
