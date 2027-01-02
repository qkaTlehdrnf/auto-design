import m27,time,json
from concurrent.futures import ProcessPoolExecutor
def pt(a):
    Vd,Lf,Q,D,L,ch,nc=a
    s=m27.setup(Lf=Lf,Vd=Vd,cap_D=D,cap_L=L,charge=ch,Q=Q,nc_e=nc)
    c=s.Cycle2(ch,D,L); c.comp.inverter=True; c.comp.em0=.93; c.comp.n=55.7; c.aux_nat=.001
    try: r=c.solve((40.,.9*s.w_sat(40.),Q/3600*1.08,23.,False,1.,1.,230.))
    except Exception as e: return dict(a=a,err=str(e))
    return dict(a=a,Te=round(r["Te"],1),Tc=round(r["Tc"],1),SH=round(r["SH"],1),SC=round(r["SC"],1),W=round(r["Wel"]),Qe=round(r["Qe"]),gh=round(r["evap"]["cond_w"]*3.6e6),x=round(r["x1"],2),Td=round(r["T2"]),res=round(max(map(abs,r["resid"])),3),M={k:round(v*1e3) for k,v in r["M"].items()},dPe=round(r["dPe"]/1e5,2))
C=[(7.,256.,285.,1.4e-3,1.8,140.,2)]
for Vd,Lf,Q in((10.,342.,400.),(12.,342.,400.)):
    for D,L in((1.5e-3,1.2),(1.6e-3,1.5),(1.7e-3,1.5),(1.8e-3,1.5)):
        for ch in(150.,170.): C.append((Vd,Lf,Q,D,L,ch,2 if Vd<11 else 3))
if __name__=="__main__":
    t=time.time()
    with ProcessPoolExecutor(4,max_tasks_per_child=4) as ex:
        for o in ex.map(pt,C): print(o,round(time.time()-t),flush=True)
