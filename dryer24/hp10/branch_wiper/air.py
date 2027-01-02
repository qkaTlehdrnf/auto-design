# 바람 저항 어림: 본 모델 (perf_air.py) 의 필터·하강 줄만 바꿈. 새 망은 뒤 줄만 / 앞뒤 줄 모두 여는 두 경우
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/.."); sys.argv=["x"]
import perf_air as P
base=P.system; A0=2*.29*.07+.29*.02
def mk(A,sh):
    def s(Q,lint=0.,**k):
        e=base(Q,lint=lint,**k); f=[x for x in e if x.startswith("린트필터")][0]; g=[x for x in e if "린트 하우징" in x][0]
        e[f]*=(A0/A)**2
        if sh: e[g]=1.2*P.dyn(Q/sh)
        return e
    return s
rear=.240*.050*.92; down=.240*.029
for n,c in {"지금":(A0,None),"도는 망, 통 빔 (앞뒤 줄)":(2*rear,down),"도는 망, 통 참 (뒤 줄만)":(rear,down)}.items():
    P.system=mk(*c)
    for l in (0,.5,.8):
        r=P.rpm_for(300/3600,lint=l); print(n,"막힘",l,"| 300 m3/h:",round(r["rpm"]),"rpm",r["dp_Pa"],"Pa",r["elec_W"],"W")
