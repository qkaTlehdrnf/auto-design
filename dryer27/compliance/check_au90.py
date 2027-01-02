import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'/mnt/project-files/dryer27/perf')
import run3,run9b as b
L=dict(tin_lim=60.,tin_tgt=59.);F=b.c(FpC=1.5,Q=340.,fanW=130.)
l=float(sys.argv[1]);r=run3.dry(load=l,X0=.9,sk=dict(b.SB,**L),cfg=F)
print(l,{k:r[k] for k in("time_min","kWh","moist","water_kg","max_Tc","max_in","trips")},flush=True)
