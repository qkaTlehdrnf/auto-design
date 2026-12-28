import json, time
from mech3d import run
S=[('A 마른 노면 강한 정상 제동 150','dry',dict(Tmax=150,t_end=5)),
   ('A2 마른 노면 정상 제동 180 (전복 한계 직전)','dry',dict(Tmax=180,t_end=5)),
   ('B 젖은 노면 급제동 250','wet',dict(Tmax=250,t_end=5)),
   ('B2 젖은 노면 패닉 400','wet',dict(Tmax=400,t_end=5)),
   ('C 자갈 250','gravel',dict(Tmax=250,t_end=8)),
   ('D 빙판 250','ice',dict(Tmax=250,t_end=15)),
   ('E 정지 상태에서 브레이크 250 유지 2초','dry',dict(Tmax=250,stationary=True,t_end=2)),
   ('F 35 km/h 순항 1초 (제동 없음)','dry',dict(Tmax=0,v0_kmh=35,t_end=1)),
   ('G 마른 노면 120 제동 중 0.05초 점프(바퀴 공중)','dry',dict(Tmax=120,airborne=(0.5,0.55),t_end=5)),
   ('N 장치 없음, 젖은 노면 250','wet',dict(Tmax=250,t_end=5,abs_on=False)),
]
out=[]
for name,s,kw in S:
    t0=time.time(); r=run(s,record_every=100,**kw)
    rec=r.pop('rec')
    r['name']=name; r['wall_s']=round(time.time()-t0,1)
    out.append(r); print(r, flush=True)
    json.dump(rec,open(f"rec_{name.split()[0]}.json",'w'))
json.dump(out,open('scenarios.json','w'),ensure_ascii=False,indent=1)
