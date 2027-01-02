# 공기 길 바깥 폭을 본체 폭의 절반 (343) 아래로: 핀 길이 286, 대신 열을 늘림
import m27,sys
from concurrent.futures import ProcessPoolExecutor
def pt(a):
    Vd,Q,D,L,ch,nc,re,rc=a
    s=m27.setup(Lf=286.,Vd=Vd,cap_D=D,cap_L=L,charge=ch,Q=Q,nc_e=nc,rows_e=re,rows_c=rc)
    c=s.Cycle2(ch,D,L); c.comp.inverter=True; c.comp.em0=.93; c.comp.n=55.7; c.aux_nat=.001
    try: r=c.solve((40.,.9*s.w_sat(40.),Q/3600*1.08,23.,False,1.,1.,230.))
    except Exception as e: return dict(a=a,err=str(e))
    return dict(a=a,Te=round(r["Te"],1),Tc=round(r["Tc"],1),SH=round(r["SH"],1),SC=round(r["SC"],1),W=round(r["Wel"]),gh=round(r["evap"]["cond_w"]*3.6e6),Td=round(r["T2"]),res=round(max(map(abs,r["resid"])),3),dPe=round(r["dPe"]/1e5,2))
C=[(Vd,360.,D,L,ch,nc,re,rc) for Vd,D,L in((10.,1.5e-3,1.2),(10.,1.5e-3,1.5)) for ch in(140.,150.) for nc,re,rc in((2,3,4),(2,4,5),(2,3,5))]
if __name__=="__main__":
    with ProcessPoolExecutor(4,max_tasks_per_child=3) as ex:
        for o in ex.map(pt,C): print(o,flush=True)
