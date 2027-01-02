import m27,json,sys
from concurrent.futures import ProcessPoolExecutor,as_completed
A=dict(Lf=256.,Vd=7.,cap_D=1.4e-3,cap_L=1.8,charge=140.,Q=285.)
B=dict(Lf=342.,Vd=10.,cap_D=1.5e-3,cap_L=1.2,charge=145.,Q=400.,fanW=129.)
C=dict(Lf=342.,Vd=12.,cap_D=1.6e-3,cap_L=1.5,charge=145.,Q=400.,fanW=129.,nc_e=3)
DOE=dict(load=4.10,X0=.472,Xend=-.04)
J=[("24in 7cc 10kg 확인",dict(load=10.,drum24=True,**A)),("A 7cc 17kg",dict(load=17.,**A)),("B 10cc 17kg",dict(load=17.,**B)),("C 12cc 17kg",dict(load=17.,**C)),
("B 10cc 8.5kg",dict(load=8.5,**B)),("A DOE",dict(**DOE,**A)),("B DOE",dict(**DOE,**B)),("C DOE",dict(**DOE,**C))]
def f(j):
    try: return j[0],m27.dry(**j[1])
    except Exception as e:
        import traceback; return j[0],dict(err=traceback.format_exc()[-300:])
if __name__=="__main__":
    out={}
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as ex:
        for fu in as_completed([ex.submit(f,j) for j in J]):
            n,r=fu.result(); out[n]=r; print(n,r,flush=True)
            json.dump(out,open("run1.json","w"),ensure_ascii=False,indent=1,default=float)
