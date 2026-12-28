# QA 12-27 20:24 힘 곡선 기준에 맞춘 U 자 걸쇠 (손 계산, 실물 없음)
# 빈 통 1.2 kg = 11.8 N, 가득 7.1 kg = 70 N. 끝 6 mm 를 0.05 간격으로 봄. s=0 이 끝까지 끼운 자리, 비탈각은 끝 a0 에서 바깥 a1 로 곧게 바뀜
import numpy as np, itertools
E=193000.
s=np.arange(0,6.01,.05)
def run(L,b,t,pre,a0,a1,mu,mt=None,lead=18,dp=0.,kf=1.):
    mt=mu if mt is None else mt
    a=np.radians(a0+(a1-a0)*s/6); T=np.tan(a)
    x=np.concatenate([[0],np.cumsum((T[1:]+T[:-1])/2*.05)])
    N=2*E*b*t**3/(4*L**3)*kf*(pre+dp+x)
    P=N*(T-mu)/(1+mu*T); R=N*(T+mu)/(1-mu*T)
    l=np.tan(np.radians(lead)); I=N[-1]*(l+mu)/(1-mu*l)
    fe,ff=11.8*mt,70*mt
    return dict(end=P[0],pmin=P.min(),ratio=P.min()/fe,fe=fe,Re=R.max()+fe,Rf=R.max()+ff,ins=I+fe,sig=1.5*E*t*(pre+dp+x[-1])/L**2,x=x[-1])
if __name__=='__main__':
    best=[]
    for L,t,pre,a0,a1 in itertools.product((50,60,70),(.5,.6,.7),(4,6,8,10,12),(45,50,55,60),(30,35,40,45)):
        r=run(L,1,t,pre,a0,a1,.2)
        b=max(4.5/r['end'],1.5*r['fe']/r['pmin'])
        if not 4<=b<=9: continue
        r=run(L,b,t,pre,a0,a1,.2)
        if r['sig']>800: continue
        best.append((r['Re'],L,round(b,1),t,pre,a0,a1,round(r['sig']),round(r['pmin'],1),round(r['x'],1)))
    best.sort(); print(*best[:8],sep='\n')
    _,L,b,t,pre,a0,a1,*_=best[0]
    f=lambda r:{k:round(float(v),1) for k,v in r.items()}
    print('고른 안',L,b,t,pre,a0,a1)
    for mu in(.15,.2,.25,.3): print('마찰 둘 다',mu,f(run(L,b,t,pre,a0,a1,mu)))
    for m,mt in((.1,.2),(.15,.25),(.2,.25)): print('스프링',m,'통 바닥',mt,f(run(L,b,t,pre,a0,a1,m,mt)))
    print('제작 오차 세게 (+0.5 mm, 두께 +3 %)',f(run(L,b,t,pre,a0,a1,.2,dp=.5,kf=1.09)))
    print('제작 오차 약하게 + 오래 (-0.5, -3 %, 힘 90 %)',f(run(L,b,t,pre,a0,a1,.2,dp=-.5,kf=.91*.9)))
    print('QA 말대로 끝으로 갈수록 가파르게 45→60, 지금 판 (40,5,0.5,예압 2)',f(run(40,5,.5,2,60,45,.2)))
