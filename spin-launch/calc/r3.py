"""r3 수치 재계산: 가속 시간, 경사로, 에너지, 비용 kg당."""
import numpy as np, json
m=5170+5960; v0=2100.; R=1200.; F=m*v0**2/R
def spin(P,kd,p=10.,m=m):
    CdA=1.0088e3/(0.5*p/(287*293)*v0**2)   # accel 결과의 가스 항력 1.009 kN @10 Pa 역산
    rho=p/(287*293); v=1.;t=s=Em=0.;dt=.05
    while v<v0:
        Fx=min(P/v,150e3); D=.5*rho*CdA*v*v+kd*m*v*v/R
        a=(Fx-D)/m
        if a<=1e-3 or t>3000: return None
        v+=a*dt; s+=v*dt; t+=dt; Em+=Fx*v*dt
    return dict(t=t,laps=s/2/np.pi/R,E_mech_GJ=Em/1e9,E_elec_GJ=Em/.85/1e9)
def ramp(deg,Lc=100.,tube=500.):
    th=np.radians(deg); arc=(th-Lc/R)*R; s=np.linspace(0,2*Lc+arc,20001)
    k=np.interp(s,[0,Lc,Lc+arc,2*Lc+arc],[0,1/R,1/R,0]); ds=s[1]; a=np.cumsum(k)*ds
    return dict(arc=arc,rise_curve=float(np.sum(np.sin(a))*ds),rise=float(np.sum(np.sin(a))*ds+tube*np.sin(th)),total=300+2*Lc+arc+tube)
o=dict(m=m,F_MN=F/1e6,E_GJ=.5*m*v0**2/1e9,ramp35=ramp(35),ramp30=ramp(30))
for P in (80e6,150e6,200e6):
    for kd in (1.4e-3,3.5e-4): o['P%d_kd%.1e'%(P/1e6,kd)]=spin(P,kd)
print(json.dumps(o,indent=1)); json.dump(o,open('calc/r3.json','w'),indent=1)
