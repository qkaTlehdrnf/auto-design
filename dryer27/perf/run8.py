"""생산기술 판정 뒤 증발기 회로 순서 (cad/evap_circuit.json) 로 다시. 모델은 33관·회로마다 같은 수만 받아 A3 을 가운데로 옮기고 B11 을 뺀 근사"""
import run3,run7_cfg as q,json,sys,hx2
S="C1 C3 B3 C2 B2 A2 A1 B1 C0 B0 A0 C4 B4 A4 A3 A6 B7 C6 B6 C5 B5 A5 C10 A10 B10 C9 C7 C8 B9 A8 B8 A7 A9".split()
P=[("ABC".index(x[0]),int(x[1:])) for x in S]; assert len(set(P))==33
o=hx2.Coil.__init__
def init(s,name,*a,**k):
    o(s,name,*a,**k)
    if name=="evap" and len(s.path)==33: assert set(s.path)==set(P); s.path=P; print("순서 바꿈",flush=True)
hx2.Coil.__init__=init
C=dict(q.NA,charge=130.); J=[("새 순서 미국 130g",dict(**run3.DOE,cfg=C)),("새 순서 17kg 130g",dict(load=17.,cfg=C))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run8_{i}.json","w"),ensure_ascii=False,default=str); print(n,r,flush=True)
