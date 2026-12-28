"""꺼진 회로의 뜨거운 지점과 이웃 층으로 번지는 열. 회로 N=24, 한 줄 12층.
1) 감지 지연 td 동안 전류 유지, 그 뒤 덤프 저항. 남은 회로는 닫힌 초전도(자속 보존). 뜨거운 지점은 단열, 구리 비율 0.2, 팩 전체 비열은 구리로 근사.
2) 뜨거운 층에서 이웃 층으로 가는 1D 열전도. 사이에 절연 d mm, 선택으로 20 K 냉각판(접촉 열저항은 절연 절반).
팩 전류 밀도 185 A/mm2(중간), 201(무거운 쪽은 낮아짐 없음으로 봄)."""
import numpy as np
JP=185e6;LAY=.0694/12;CU=.2;TS=20.
T_=np.array([4,20,30,40,50,77,100,150,200,300,500.]);C_=np.array([.1,7.5,27,60,99,195,254,313,356,385,410])*8960;RH=np.array([1e-9,1e-9,1.1e-9,1.25e-9,1.5e-9,3e-9,4.5e-9,8e-9,1.15e-8,1.75e-8,3e-8])
Tg=np.linspace(20,500,4801);cg=np.interp(Tg,T_,C_);Hg=np.r_[0,np.cumsum((cg[1:]+cg[:-1])/2*np.diff(Tg))]
def hot(td,tau,KC,nl=1,N=24):
    """tau = L/R(자기 인덕턴스 기준). 유효 인덕턴스는 남은 회로가 자속을 이어받아 작아짐"""
    M=KC*np.ones((N,N))+(1-KC)*np.eye(N);q=slice(0,nl);s=slice(nl,N);Le=M[q,q]-M[q,s]@np.linalg.solve(M[s,s],M[s,q]);le=np.linalg.eigvalsh(Le).max()
    dt=2e-4;H=0.;i=1.;t=0.
    while i>.02 and t<20:
        T=np.interp(H,Hg,Tg)
        if T>=499: return 500.,le
        H+=np.interp(T,T_,RH)*(i*JP/CU)**2*CU*dt
        if t>=td: i*=1-dt/(tau*le)
        t+=dt
    return float(np.interp(H,Hg,Tg)),le
def spread(Th,d,plate,Tmax=137.,op=.31,s=1.14):
    """이웃 층 평균 온도의 최고값과 0.9 Ic를 넘는 시각. 구리 냉각판(plate)이면 층 사이 절연 가운데가 20 K로 고정"""
    k=.15;n=12;H=np.full(n,np.interp(31.,Tg,Hg));H[5]=np.interp(Th,Tg,Hg);dt=.005;lim=20+TS*np.log(.9/op/s);t=0;mx=0;tx=None
    while t<Tmax:
        T=np.interp(H,Hg,Tg);q=k*(T[1:]-T[:-1])/d if not plate else np.zeros(n-1);dq=np.zeros(n);dq[:-1]+=q;dq[1:]-=q
        if plate: dq-=2*k*(T-20)/(d/2)
        H=np.maximum(H+dq*dt/LAY,0);t+=dt;m=max(T[4],T[6]);mx=max(mx,m)
        if tx is None and m>lim: tx=t
    return mx,lim,tx
if __name__=='__main__':
    print('1) 뜨거운 지점 K (감지 지연 s x 덤프 시정수 tau s)')
    for KC in(.3,.9):
        for tau in(.1,.3,1.): print('KC %.1f tau %.1f 유효 인덕턴스 %.2f '%(KC,tau,hot(.01,tau,KC)[1]),' '.join('td%.2f:%.0f'%(td,hot(td,tau,KC)[0]) for td in(.01,.02,.05,.1,.2,.5)))
    print('2) 이웃 층 최고 온도 K / 한계 K / 넘는 시각 s')
    for op,s in((.31,1.14),(.22,1.05)):
      for plate in(0,1):
        for d in(.0005,.001,.002): print('I/Ic %.2f 냉각판 %d 절연 %.1f mm '%(op,plate,d*1e3),' '.join('%dK:%.0f/%.0f/%s'%((Th,)+tuple(spread(Th,d,plate,op=op,s=s)[:2])+(('%.2f'%spread(Th,d,plate,op=op,s=s)[2]) if spread(Th,d,plate,op=op,s=s)[2] else '없음',)) for Th in(60,100,150,200)))
