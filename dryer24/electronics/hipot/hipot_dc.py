# 완성품 직류 내전압: L+N 묶음에 1,800 V. 마디 L, P(BUS+), M(BUS-), W(모터 상) 와 접지 사이 용량. 다이오드 0.7 V, 1 kΩ. 음해법
import numpy as np
R=1e3
def run(Cy=5.28e-9,Cp=1e-9,Cw=4.5e-9,fault=None,Rf=1e6,ramp=1.0,hold=1.0,V=1800,dis=0.2,sign=1,lead=True,Cb=660e-6):
    n=4; C=np.zeros((n,n))
    for i,c in ((0,Cy),(1,Cp/2),(2,Cp/2),(3,Cw)): C[i,i]+=c
    C[1,1]+=Cb;C[2,2]+=Cb;C[1,2]-=Cb;C[2,1]-=Cb
    D=[(0,1),(2,0),(3,1),(2,3)]; v=np.zeros(n); dt=1e-3; out=[]
    T=ramp+hold+dis; ipk=0; ich=[]; ih=[]; vh=None
    for k in range(int(T/dt)):
        t=(k+1)*dt; on=t<=ramp+hold; vs=sign*V*min(t/ramp,1) if on else 0; Rs=1e4 if on else 1e5
        if not lead: Rs=1e12
        x=v.copy(); st=[None]*4
        for it in range(12):
            G=C/dt; b=C@v/dt; G=G.copy(); G[0,0]+=1/Rs; b[0]+=vs/Rs
            for i in range(n): G[i,i]+=1e-12
            if fault is not None: G[fault,fault]+=1/Rf
            ns=[]
            for (a,c) in D:
                s=x[a]-x[c]>.7; g=1/R if s else 1e-10
                ns.append(s); G[a,a]+=g;G[c,c]+=g;G[a,c]-=g;G[c,a]-=g
                if s: b[a]+=.7*g;b[c]-=.7*g
            x=np.linalg.solve(G,b)
            if ns==st: break
            st=ns
        v=x; i=(vs-v[0])/Rs
        if on and .3*ramp<t<.9*ramp: ich.append(abs(i))
        if on and t>ramp+.5*hold: ih.append(abs(i)); vh=v.copy()
    return np.mean(ich)*1e6,np.max(ih)*1e6,vh,v
for nm,kw in [('정상 최대 용량',{}),('정상 최소 용량',dict(Cy=3.52e-9,Cp=.8e-9,Cw=3.96e-9)),('음의 전압',dict(sign=-1)),('모터·압축기 안 꽂힘',dict(Cw=.05e-9)),('시험선 빠짐',dict(lead=False)),
  ('L 고장 1 MΩ',dict(fault=0)),('BUS+ 고장 1 MΩ',dict(fault=1)),('BUS- 고장 1 MΩ',dict(fault=2)),('모터 권선 고장 1 MΩ',dict(fault=3))]:
    a,b,h,e=run(**kw); print(f'{nm}: 충전 {a:.1f} uA, 유지 {b:.1f} uA, 유지 때 L/B+/B-/상 {np.round(h)}, 0.2 s 방전 뒤 {np.round(e,1)}')
print('AC 1200V 60Hz mA', [round(2*np.pi*60*1200*c*1e3,2) for c in (8.28e-9,10.35e-9)])
