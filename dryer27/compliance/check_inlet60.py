import sys,json;sys.dont_write_bytecode=True
sys.path.insert(0,'/mnt/project-files/dryer27/perf')
import run3,run9b as b
L=dict(tin_lim=60.,tin_tgt=59.)   # 펌웨어: 한도 60, 57 부터 1 K 당 8 Hz 감속 (hp_ctrl.c:913)
J={'us0':dict(**b.U,sk=dict(b.S0,**L),cfg=b.c(**b.F)),'us15':dict(**b.U,sk=dict(b.SB,**L),cfg=b.c(**b.F)),'17_0':dict(load=17.,sk=dict(b.S0,**L),cfg=b.c(**b.F)),'17_15':dict(load=17.,sk=dict(b.SB,**L),cfg=b.c(**b.F))}
n=sys.argv[1];r=run3.dry(**J[n]);print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
