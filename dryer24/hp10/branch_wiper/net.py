# 앞 줄에도 바람이 실제로 가는지: 뒤 망 || (위 틈 + 앞 망) 병렬 저항. 간단 식, CFD 아님.
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/.."); sys.argv=["x"]
import perf_air as P
base=P.system; A0=2*.29*.07+.29*.02; Q0=300/3600
e=base(Q0); f=[k for k in e if k.startswith("린트필터")][0]; g=[k for k in e if "린트 하우징" in k][0]
K=e[f]/P.dyn(Q0/A0)      # 망의 손실 계수
def aeq(rear,front,slot,Ks=2.0,ck=1.0):
    """rear, front: 여는 망 넓이 m2, slot: 앞으로 가는 틈 m2, Ks: 꺾임 둘, ck: 망 손실 배수"""
    kk=K*ck; gr=rear/kk**.5; gf=0 if front*slot==0 else 1/(kk/front**2+Ks/slot**2)**.5
    return (gr+gf)*K**.5, gf/(gr+gf)
def run(rear,front,slot,lint=0,sig=.37,down=.00749,Ks=2.0):
    """sig: 망의 열린 넓이 비율, down: 아래 구멍 m2 (area.py)"""
    sg=sig*(1-lint); kk=1.3*(1-sg)+(1/sg-1)**2
    A,sh=aeq(rear,front,slot,Ks,kk/K)
    def s(Q,lint=0.,**k):
        d=base(Q,**k); d[f]=K*P.dyn(Q/A); d[g]=1.2*P.dyn(Q/down); return d
    P.system=s; r=P.rpm_for(Q0); P.system=base
    return round(sh*100),round(r["rpm"]),r["elec_W"]
if __name__=="__main__":
    r0=P.rpm_for(Q0); print("지금 필터:",round(r0["rpm"]),"rpm",r0["elec_W"],"W")
    print("경우: (앞 줄 몫 %, rpm, W), 300 m3/h. 망 넓이는 살 8 % 뺌, 롤러 옆 창은 안 셈")
    R2=.240*.050*.92; R3=.240*.053*.92; S=.245*.0055
    print("2판 (망 37 %, 아래 구멍 6960): 통 빔",run(R2,R2,S,0,.37,.00696),"통 참",run(R2,0,0,0,.37,.00696))
    for sig in (.37,.46):
        for l in (0,.1,.2,.3,.5): print("3판 망 열린 넓이",sig,"막힘",l,"통 빔",run(R3,R3,S,l,sig),"통 참",run(R3,0,0,l,sig))
    print("새는 틈 25 mm2 일 때 안 걸러지는 바람 %",round(100*(25e-6/1.6**.5)/(R3/((1.3*.54+(1/.46-1)**2))**.5),2))
