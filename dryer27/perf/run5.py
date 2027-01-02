"""run3 과 같은 보호, 송풍 전력만 118 -> 160 W (풍량 1.26배면 압력이 1.25~1.52배라 145~176 W; 전장 지적). python3 run5.py <번호>"""
import run3,json,sys
D=dict(run3.D,fanW=160.)
J=[("17kg 23C",dict(load=17.,cfg=D)),("17kg 35C",dict(load=17.,sk=run3.H,cfg=D)),("미국 55.7/45",dict(**run3.DOE,cfg=D)),("미국 130g",dict(**run3.DOE,cfg=dict(D,charge=130.))),("17kg 130g",dict(load=17.,cfg=dict(D,charge=130.))),("10.5kg",dict(load=10.5,cfg=D)),("5.25kg",dict(load=5.25,cfg=D)),("10kg",dict(load=10.,cfg=D))]
i=int(sys.argv[1]); n,k=J[i]
try: r=run3.dry(**k)
except Exception:
    import traceback; r=dict(err=traceback.format_exc()[-600:])
json.dump({n:r},open(f"run5_{i}.json","w"),ensure_ascii=False,default=str); print(n,r,flush=True)
