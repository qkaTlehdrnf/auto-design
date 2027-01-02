# 정류기 + 큰 콘덴서 (PFC 스위칭 쉼, 인덕터는 길에 남음), 도는 동안 P. A 급 선과 견줌. 히터는 저항이라 기본파만
import numpy as np
lim={3:2.3,5:1.14,7:.77,9:.4,11:.33,13:.21}; lim.update({n:.15*15/n for n in range(15,40,2)})
def run(P,V,f,L,C,R=.5):
  dt=1/f/8000; v=V*1.414*.97;i=0;I=[];N=int(8000*24)
  for k in range(N):
    vs=abs(V*2**.5*np.sin(2*np.pi*f*k*dt)); di=(vs-1.8-R*i-v)/L*dt; i=max(0,i+di); v+=(i-P/max(v,50))/C*dt
    if k>=N-8000*4: I.append(i if np.sin(2*np.pi*f*k*dt)>=0 else -i)
  F=np.abs(np.fft.rfft(I))*2/len(I); return [F[4*n]/2**.5 for n in range(1,40)],v
for V,f in((230,50),(220,60)):
  for P in(180,270,350):
    for L in(.2e-3,.5e-3,1e-3,3e-3,10e-3):
      h,v=run(P,V,f,L,680e-6); r={n:h[n-1]/lim[n] for n in lim}; w=max(r,key=r.get); print(V,P,'W L',L*1e3,'mH  가장 센 차수',w,round(r[w]*100),'%  3차',round(r[3]*100),'% 버스',round(v))
