"""24인치 히트펌프 모듈을 그대로 (핀 256, 응축기 4열) 쓰는 안: 새 금형과 부품 차이를 없앨 수 있는지. 보호는 run3 과 같음. python3 run4.py <번호>"""
import run3,json,sys
M7=dict(Lf=256.,Vd=7.,cap_D=1.4e-3,cap_L=1.8,charge=140.,Q=320.,fanW=92.*(320/285)**2,rows_c=4)
M10=dict(M7,Vd=10.,cap_D=1.5e-3,cap_L=1.5)
J=[("24모듈 7cc 17kg",dict(load=17.,cfg=M7)),("24모듈 10cc 17kg",dict(load=17.,cfg=M10)),("24모듈 7cc 미국",dict(**run3.DOE,hzr=55.7,cfg=M7)),("24모듈 10cc 미국",dict(**run3.DOE,cfg=M10))]
i=int(sys.argv[1]); n,k=J[i]
try: r=run3.dry(**k)
except Exception:
    import traceback; r=dict(err=traceback.format_exc()[-600:])
json.dump({n:r},open(f"run4_{i}.json","w"),ensure_ascii=False,default=str); print(n,r,flush=True)
