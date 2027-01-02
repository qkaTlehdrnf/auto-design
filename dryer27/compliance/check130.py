"""인증 확인: 27인치 130 g 의 빠진 줄 (설계 run7.py 와 같은 모델·인자). python3 check130.py <번호>"""
import sys,json; sys.path.insert(0,'/mnt/project-files/dryer27/perf'); sys.dont_write_bytecode=True
import run3
NA=dict(run3.D,fanW=160.,nE=11,nc_e=3)
def C(**k): return dict(NA,**k)
DOE=run3.DOE
# tc_off: 모델이 읽는 값 - 실제 값. 기본 -1.0 (설계 run7 은 이 기본값)
J=[("미국 130g 센서 +1.5",dict(**DOE,cfg=C(charge=130.),sk=dict(tc_off=1.5))),("17kg 35C 130g 센서 0",dict(load=17.,cfg=C(charge=130.),sk=dict(run3.H,tc_off=0.))),
("17kg 23C 130g 센서 +1.5",dict(load=17.,cfg=C(charge=130.),sk=dict(tc_off=1.5))),("미국 125g 센서 0",dict(**DOE,cfg=C(charge=125.),sk=dict(tc_off=0.))),
("미국 130g 센서 0",dict(**DOE,cfg=C(charge=130.),sk=dict(tc_off=0.))),
("17kg 35C 125g 센서 0",dict(load=17.,cfg=C(charge=125.),sk=dict(run3.H,tc_off=0.))),("17kg 23C 125g 센서 0",dict(load=17.,cfg=C(charge=125.),sk=dict(tc_off=0.))),("17kg 23C 130g 센서 0",dict(load=17.,cfg=C(charge=130.),sk=dict(tc_off=0.)))]
if __name__=="__main__":
    i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); print(json.dumps({n:r},ensure_ascii=False,default=str),flush=True)
