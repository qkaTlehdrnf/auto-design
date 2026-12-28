# Electronic ABS: rear (unbraked) wheel gives true speed; servo limits front brake torque to hold slip ~ target
import sys, math; sys.path.insert(0,'.')
from sim import mu, SURF, g, M, L, Lr, h, R, Iw
def run_e(surface, v0_kmh=25, Tmax=250, grab=0.15, s_on=0.15, s_off=0.06, tau_act=0.02, dec_cap=None, dt=5e-5):
    D=SURF[surface]; v=v0_kmh/3.6; w=v/R; t=0; x=0; Tb=0; cap=Tmax; max_lock=0; cur=0; flip=False; ft=0
    while v>0.05 and t<40:
        Tcmd=Tmax*min(1,t/grab)
        slip=max(0,min(1,(v-w*R)/max(v,0.1)))
        # simple bang-bang-with-hysteresis on torque cap (servo pulls cable anchor)
        if slip>s_on: cap=max(0.0,cap-3000*dt)   # back off fast
        elif slip<s_off: cap=min(Tmax,cap+600*dt) # rebuild slower
        tgt=min(Tcmd,cap)
        Tb+= (tgt-Tb)*dt/tau_act
        m_=mu(slip,D); den=1-m_*h/L; Nf=M*g*Lr/L/den if den>0 else 1e9; Nr=M*g-Nf
        if Nr<0: Nf=M*g; ft+=dt; flip = flip or ft>0.15
        else: ft=0
        Fx=m_*Nf; Tt=Fx*R
        if w<=0 and Tb>=Tt: alpha=0; w=0
        else: alpha=(Tt-Tb)/Iw
        w=max(0,w+alpha*dt); v=max(0,v-Fx/M*dt); x+=v*dt; t+=dt
        if slip>0.95: cur+=dt; max_lock=max(max_lock,cur)
        else: cur=0
    return dict(dist=round(x,2),max_lock=round(max_lock,3),flip=flip)
EX={'dry': 4.56, 'wet': 5.06, 'gravel': 10.21, 'ice': 35.92}
for Tm in (250,400):
    for s in SURF:
        r=run_e(s,Tmax=Tm); print(s,Tm,r,round(r['dist']/EX[s],2))
