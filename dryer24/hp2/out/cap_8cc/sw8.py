import sys, os, json, itertools, time
sys.path.insert(0, "/mnt/project-files/dryer24/hp2")
import sim2
from sim2 import *
air = (40.0, 0.9 * w_sat(40.0), 0.0900, 23.0, False, 1.0, 1.0, 230.0)
rows_ = int(sys.argv[1]); out = []
sim2.EV = Coil("evap", rows_, 8, 18.75, 58.6 / 3, 2.54, 256.0, nseg=8)
t0 = time.time()
for D, L, ch in itertools.product((1.4e-3, 1.5e-3), (1.6, 2.0, 2.5, 3.0), (115, 125, 135, 140, 145)):
    c = Cycle2(ch, D, L, Vd=8.0, aux_pos="discharge", liq_D=3.26e-3)
    try: s = c.solve(air)
    except Exception as e: print("fail", D, L, ch, e); continue
    r = dict(rows=rows_, D=D*1e3, L=L, ch=ch, SH=round(s["SH"],1), SC=round(s["SC"],1), Tdis=round(s["T2"],1), Wel=round(s["Wel"]),
             Qc=round(s["Qc"]), dehum=round(s["evap"]["cond_w"]*3.6e6), res=max(map(abs, s["resid"])), Mev=round(s["M"].get("evap",0)*1e3,1))
    r["smer"] = round(r["dehum"]/(r["Wel"]+250), 3); out.append(r); print(r, round(time.time()-t0), flush=True)
json.dump(out, open(f"/tmp/sw/sw8_{rows_}.json","w"))
