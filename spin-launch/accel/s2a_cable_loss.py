"""(2a) 기준안 점검: 썰매가 지나갈 때 트랙 NbTi 케이블이 받는 자기장 펄스와 손실."""
from common import *
import sys; sys.path.insert(0,'../calc')
from magnet import force,cond
F,_,Bpk=force(OFF,0,IS,IS,A,ZT,H,W)
# 썰매가 만드는 자기장(트랙 케이블 위치)
S=np.vstack([cond(sg*A+OFF,s*ZT,W,W,sg*IS) for s in(1,-1) for sg in(1,-1)])
T=cond(A,ZT+H,W,W,1)
d=T[:,None,:2]-S[None,:,:2];q=(d**2).sum(-1);B=MU0/2/np.pi*S[None,:,2]/q
b=np.hypot((B*d[...,0]).sum(1),(B*d[...,1]).sum(1))
def NbTi(B,T,J5=3000.):  # Bottura 2000: C0 27.04 T, a .57 b .9 g 2.32, Bc20 14.5 T, Tc0 9.2 K, J(5T,4.2K)=J5 (LHC급 약 3000 A/mm2)
    t=T/9.2; Bc=14.5*(1-t**1.7); x=np.clip(B/Bc,1e-3,.9999); return J5*27.04/B*x**.57*(1-x)**.9*(1-t**1.7)**2.32
dB=b.mean(); tr=.8/V      # 코일 끝(약 0.8 m)이 지나가는 시간
Jc=NbTi(4.,4.5)*1e6; df=7e-6
Qh=2*2/(3*np.pi)*Jc*df*dB            # 들어올 때+나갈 때, NbTi 부피당
tau=.02                                # 러더퍼드/꼬임 케이블 결합 시정수 10~100 ms 범위 중 가정
Qc=2*dB**2/MU0*min(tau/tr,.5)          # 결합전류 손실 상한 근사, 도체 부피당
dH=5e3*(6.5**4-4.5**4)/(4*4.5**3)      # NbTi/Cu 비열 약 5 kJ/m3K @4.5K 에서 6.5 K까지, 어림
r=dict(F_MN_m=F/1e6,Bpeak_T=Bpk,pulse_T=dB,pulse_max_T=b.max(),dBdt_T_s=dB/tr,hyst_kJ_m3=Qh/1e3,coupling_kJ_m3=Qc/1e3,quench_margin_kJ_m3=dH/1e3,
 NbTi_Jc_at_peak=NbTi(Bpk,4.5),cable_J_A_mm2=IS/(W*W)/1e6,per_lap_heat_GJ=Qc*4*W*W*2*np.pi*R/1e9)
save('cable_baseline',r); print({k:round(float(v),3) for k,v in r.items()})
