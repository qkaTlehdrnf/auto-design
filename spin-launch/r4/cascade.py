"""회로 상실의 연쇄. 자속을 보존하는 닫힌 초전도 회로 N개, 한계 전류 Ic(T)를 넘으면 퀜치해 시정수 tau로 꺼짐.
L_ij = L(d_ij + (1-d_ij) KC). 각 회로의 자속 = 처음 자속 + 간격 변화 몫(동역학에서 따로 곱함).
heat: 0 발열 없음, 1 자기 층의 변화만, 2 모든 층이 가장 큰 변화를 겪는 상한.
온도: 단열, 테이프의 자기 이력 손실 q = Jt w/4 |dB| (완전 침투 상한식), 국부 dB = 이웃 층과의 전류 차이가 만드는 자기장 변화 상한 mu0 J_pack t_layer |s-1|.
op: 20 K, 최대 자기장에서 운전 I/Ic. 한계는 LIM*Ic(T). 결과: 총 전류 비 a(t), 상실 수, 가장 큰 I/Ic(T)."""
import numpy as np
TS=float(__import__('os').environ.get('TSTAR','20'))   # Ic ~ exp(-T/T*)
# 구리로 본 부피 엔탈피 J/m3 (비열 J/kgK: 20 K 7.5, 30 27, 40 60, 50 99, 77 195)
_T=np.linspace(20,77,400);_c=np.interp(_T,[20,30,40,50,77],[7.5,27,60,99,195])*8960;_H=np.r_[0,np.cumsum((_c[1:]+_c[:-1])/2*np.diff(_T))]
def cascade(nl,KC,op,N=12,tau=.3,T=.8,dt=2e-5,LIM=.9,JP=228.,layer=.0625/6,fill=.4,w=.004,spread=.03,seed=0,heat=1.,dT0=0.):
    n=int(T/dt)+1;rng=np.random.default_rng(seed);step=20;ic=1+spread*np.minimum(rng.standard_normal(N),0)*1.   # 회로별 Ic 산포(낮은 쪽만)
    order=np.argsort(ic);lost=np.zeros(N,bool);lost[rng.permutation(N)[:nl]]=1;tq=np.where(lost,0.,np.inf);s=np.ones(N);E=np.zeros(N);a=np.ones(n);pk=0.
    Mx=KC*np.ones((N,N))+(1-KC)*np.eye(N);phi=Mx@np.ones(N);Tt=np.full(N,20.+dT0);H0=np.interp(20+dT0,_T,_H)
    for k in range(0,n,step):
        t=k*dt;q=np.isfinite(tq);il=np.where(q,np.exp(-np.maximum(t-np.where(q,tq,0),0)/tau)*np.where(q,s0 if k else 1.,0),0.)
        up=~q
        if up.any(): il[up]=np.linalg.solve(Mx[np.ix_(up,up)],phi[up]-Mx[np.ix_(up,q)]@il[q])
        dB=4e-7*np.pi*JP*1e6*layer*np.abs(il-s);E+=heat*(JP*1e6/fill/op)*w/4*dB*np.exp(-(Tt-20)/TS)
        
        if heat==2: dBx=4e-7*np.pi*JP*1e6*layer*np.abs(il-s).max();E=E-(JP*1e6/fill/op)*heat*w/4*dB*np.exp(-(Tt-20)/TS)+(JP*1e6/fill/op)*w/4*dBx*np.exp(-(Tt-20)/TS)*1.   # 상한: 모든 층이 가장 크게 변한 층의 dB를 겪음
        s=il;Tt=np.interp(H0+E,_H,_T);r=op*s/(ic*np.exp(-(Tt-20)/TS))
        if up.any(): pk=max(pk,r[up].max())
        new=up&(r>LIM)
        if k==0: s0=np.ones(N)
        s0=np.where(new,s,s0);tq=np.where(new,t,tq)
        a[k:k+step]=s.mean()
    return a,int(np.isfinite(tq).sum()),pk,float(Tt.max())
if __name__=='__main__':
    import json;o=[]
    print('처음 상실 수 -> 끝까지 상실 수(최대 I/Ic(T), 최고 온도 K). 무작위 배치와 Ic 산포 6가지 중 최악')
    for N in(12,24):
     for heat,dT in((0,0),(2,0),(2,5)):
      for op in(.22,.30,.45,.60,.70):
        for KC in(.3,.6,.9):
            r=[];JPo=228.*(op/.284)**(2/2.455) if op<.284 else 228.
            for nl in range(1,7):
                b=[cascade(nl,KC,op,N=N,heat=heat,dT0=dT,seed=i,JP=JPo,layer=.0625*(228/JPo)**.5/(N/2),dt=1e-4) for i in range(6)];w=max(b,key=lambda q:(q[1],q[2]));o.append(dict(N=N,heat=heat,dT0=dT,op=op,KC=KC,nl=nl,end=w[1],peak=w[2],Tmax=w[3],a_end=float(w[0][-1])));r.append('%d->%d(%.2f,%.0f)'%(nl,w[1],w[2],w[3]))
            print('N%d 발열%d 시작+%dK op %.2f KC %.1f '%(N,heat,dT,op,KC),' '.join(r),flush=True)
    json.dump(o,open('cascade.json','w'))
