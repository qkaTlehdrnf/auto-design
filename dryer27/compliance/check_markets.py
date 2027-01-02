import sys,json;sys.dont_write_bytecode=True
sys.path.insert(0,'/mnt/project-files/dryer27/perf')
import run3,run9b as b
L=dict(tin_lim=60.,tin_tgt=59.);S=dict(b.S0,**L);B=dict(b.SB,**L);F=b.c(FpC=1.5,Q=340.,fanW=130.)
n,l,s=sys.argv[1],float(sys.argv[2]),sys.argv[3]
r=run3.dry(load=l,sk=S if s=='0' else B,cfg=F)
print(l,s,{k:r[k] for k in("time_min","kWh","moist","water_kg","max_Tc","max_in","trips")},flush=True)
