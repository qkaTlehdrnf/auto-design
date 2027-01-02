"""히트펌프 D안: 10 cc, 핀 길이 286 (공기 길 바깥 폭 335 < 본체 폭 절반 343), 증발기 3열 그대로, 응축기 5열, 360 m3/h. 경우 하나씩 python3 run2.py <번호>"""
import m27,json,sys
D=dict(Lf=286.,Vd=10.,cap_D=1.5e-3,cap_L=1.5,charge=145.,Q=360.,fanW=118.,rows_c=5)
A=dict(Lf=256.,Vd=7.,cap_D=1.4e-3,cap_L=1.8,charge=140.,Q=285.)
DOE=dict(load=4.10,X0=.472,Xend=-.04)
J=[("D DOE",dict(**DOE,**D)),("D 17kg",dict(load=17.,**D)),("D 8.5kg",dict(load=8.5,**D)),("24in 10kg 확인",dict(load=10.,drum24=True,**A)),
("D 17kg 35C",dict(load=17.,T_amb=35.,RH_amb=.6,**D)),("D DOE 70Hz",dict(**DOE,hzw=70.,hzr=65.,**D)),("D 10kg",dict(load=10.,**D))]
i=int(sys.argv[1]); n,k=J[i]
try: r=m27.dry(**k)
except Exception as e:
    import traceback; r=dict(err=traceback.format_exc()[-500:])
json.dump({n:r},open(f"run2_{i}.json","w"),ensure_ascii=False,default=float); print(n,r)
