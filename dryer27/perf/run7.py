"""법률 판정 (EP3617392B1: 응축기/증발기 부피비 > 1.1 이고 응축기 200 cc 이상이면 걸림) 을 피하는 열교환기. 송풍 160 W.
가: 응축기 5열 x 6 = 30관. 나: 증발기 3열 x 11 = 33관 (회로 셋), 응축기 5열 x 7 = 35관 -> 부피비 1.06. 깊이는 둘 다 그대로"""
import run3,json,sys
B=dict(run3.D,fanW=160.); GA=dict(B,nC=6); NA=dict(B,nE=11,nc_e=3)
J=[("나 미국",dict(**run3.DOE,cfg=NA)),("가 미국",dict(**run3.DOE,cfg=GA)),("나 17kg 23C",dict(load=17.,cfg=NA)),("가 17kg 23C",dict(load=17.,cfg=GA)),("나 17kg 35C",dict(load=17.,sk=run3.H,cfg=NA)),("나 미국 130g",dict(**run3.DOE,cfg=dict(NA,charge=130.))),("나 17kg 130g",dict(load=17.,cfg=dict(NA,charge=130.))),("나 10.5kg",dict(load=10.5,cfg=NA)),("나 5.25kg",dict(load=5.25,cfg=NA)),
("나 17kg 23C 팬",dict(load=17.,sk=dict(aux_room=20.),cfg=NA))]
i=int(sys.argv[1]); n,k=J[i]
try: r=run3.dry(**k)
except Exception:
    import traceback; r=dict(err=traceback.format_exc()[-600:])
json.dump({n:r},open(f"run7_{i}.json","w"),ensure_ascii=False,default=str); print(n,r,flush=True)
