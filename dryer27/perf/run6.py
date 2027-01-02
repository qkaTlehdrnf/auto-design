"""응축기 6열 (19.2 mm 더 깊음), 송풍 165 W. 나머지는 run5 와 같음"""
import run3,json,sys
D=dict(run3.D,fanW=165.,rows_c=6)
J=[("6열 17kg 23C",dict(load=17.,cfg=D)),("6열 미국",dict(**run3.DOE,cfg=D)),("6열 10.5kg",dict(load=10.5,cfg=D)),("6열 17kg 35C",dict(load=17.,sk=run3.H,cfg=D))]
i=int(sys.argv[1]); n,k=J[i]
try: r=run3.dry(**k)
except Exception:
    import traceback; r=dict(err=traceback.format_exc()[-600:])
json.dump({n:r},open(f"run6_{i}.json","w"),ensure_ascii=False,default=str); print(n,r,flush=True)
