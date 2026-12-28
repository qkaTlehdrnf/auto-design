"""방식/크기 비교: (A) 진공 회전 팔, (B) 원형 자기부상 트랙. SI 단위. 개념 수준 추정."""
import numpy as np, json
from math import erf
g=9.80665; rho_p=1800.; D=0.8; m=5000.
out=[]
print("A 회전 팔 (T1100 60%Vf 3460 MPa, 안전율 2, rho 1600)")
S=3460e6/2; rc=1600.
for v in (1500,2100,2500,3000):
    b=(rc*v*v/2/S)**.5; ratio=np.sqrt(np.pi)*b*np.exp(b*b)*erf(b)
    for R in (50,100,200):
        a=v*v/R; d=dict(kind='A',v=v,R=R,g=a/g,taper=np.exp(b*b),arm_t=ratio*m/1e3,prop_MPa=rho_p*a*D/1e6,unbal_MN=m*a/1e6)
        out.append(d); print({k:(x if isinstance(x,str) else round(float(x),1)) for k,x in d.items()})
print("B 원형 트랙, 썰매 4 t")
for v in (1500,2100,2500,3000):
    for R in (500,1000,1500,3000):
        a=v*v/R; F=(m+4000)*a
        d=dict(kind='B',v=v,R=R,g=a/g,prop_MPa=rho_p*a*D/1e6,F_MN=F/1e6,F_per_m_MN=F/8/1e6,E_GJ=.5*(m+4000)*v*v/1e9,lap_s=2*np.pi*R/v,len_km=2*np.pi*R/1e3)
        out.append(d); print({k:(x if isinstance(x,str) else round(float(x),2)) for k,x in d.items()})
json.dump(out,open('trade.json','w'),indent=1,default=float)
