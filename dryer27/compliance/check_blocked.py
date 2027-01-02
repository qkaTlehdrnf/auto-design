import sys,json;sys.dont_write_bytecode=True
sys.path.insert(0,'/mnt/project-files/dryer27/perf')
import run3,run9b as b,m27
L=dict(tin_lim=60.,tin_tgt=59.,h67=True)  # 펌웨어: 57 감속, 60 정지 (최소 3분), 시간당 기동 6번 → H67
q=lambda r,w:dict(FpC=1.5,Q=354.*r,fanW=160.*w)
S={'23':dict(b.S0,**L),'35':dict(run3.H,tc_off=0.,**L)}
t=sys.argv[1]; H={}
orig=b.__dict__.get('x')
import sim2q
r0=sim2q.run
def run(*a,**k):
    r=r0(*a,**k); H['log']=r[1]; return r
sim2q.run=run
r=run3.dry(load=17.,sk=S[t],cfg=b.c(**q(.345,.571)))
ep=[];p=None;lg=H.get('log',[])
for x,y in zip(lg,lg[1:]):
    v=x.get('Tin');d=(y['t']-x['t'])*60
    if v is not None and v>60:
        p=p or [round(x['t'],1),0,0,0]; p[1]+=d;p[2]=max(p[2],round(float(v),1));p[3]=max(p[3],round(float(x['Tout'] or 0),1))
    elif p: ep.append(p);p=None
print(t,{k:r[k] for k in("time_min","moist","max_Tc","max_in","max_Pc","max_Tdis","trips","aux_min")},'60넘음 s',round(sum(e[1] for e in ep)),ep,flush=True)
