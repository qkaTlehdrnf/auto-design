"""라인 균형: 사람 수 최소 -> 자리(공정 위치) 수 최소 -> 최대 사이클 최소. 한 자리에 앞/뒤 등 구역이 다른 두 사람까지."""
import sys,json
from ortools.sat.python import cp_model
from process import E,B
vol=int(sys.argv[1]); shifts=int(sys.argv[2]) if len(sys.argv)>2 else 1
DAYS,MIN,OEE=245,450,0.85
takt=DAYS*MIN*shifts*60*OEE/vol
S=10; tk=int(takt*S); 
JIG=['M70','M71','M72','M73','M74','M75','M76','M85','M77']; ALL=E; D={e[0]:e for e in E}
PRE=[e for e in E if e[0]<'M70' ]; POST=[e for e in E if e[0] not in JIG and e not in PRE]
def setE(sub):
    global E,n,t,idx
    keep={e[0] for e in sub}; E=[(a,b,z,s_,[q for q in p if q in keep],c) for a,b,z,s_,p,c in sub]; n=len(E); t=[int(round(e[3]*S)) for e in E]; idx={e[0]:i for i,e in enumerate(E)}
def solve(P,W,limit,fixW=None):
    m=cp_model.CpModel(); 
    # 자리 p, 사람칸 k(0,1)
    x={(i,p,k):m.new_bool_var('') for i in range(n) for p in range(P) for k in(0,1)}
    pos=[m.new_int_var(0,P-1,'') for _ in range(n)]; T=m.new_int_var(0,tk,'T')
    u={(p,k):m.new_bool_var('') for p in range(P) for k in(0,1)}
    Z=['F','K','L','G']; z={(p,k,q):m.new_bool_var('') for p in range(P) for k in(0,1) for q in Z}
    for i in range(n):
        m.add_exactly_one(x[i,p,k] for p in range(P) for k in(0,1)); m.add(pos[i]==sum(p*x[i,p,k] for p in range(P) for k in(0,1)))
    for p in range(P):
        for k in(0,1):
            L=sum(t[i]*x[i,p,k] for i in range(n)); m.add(L<=T); 
            for i in range(n): m.add_implication(x[i,p,k],u[p,k])
            # 회전대가 있어 사람은 한 자리에서 구역 2개까지 (받침을 돌림), 두 사람이면 구역 1개씩
            m.add(sum(z[p,k,q] for q in Z)<=3); 
            for q in Z:
                m.add_implication(z[p,k,q],u[p,k])
            for i in range(n):
                if E[i][2] in Z: m.add_implication(x[i,p,k],z[p,k,E[i][2]])
        m.add_implication(u[p,1],u[p,0])
        for q in Z: m.add(z[p,0,q]+z[p,1,q]<=1)
        for k in(0,1): m.add(sum(z[p,k,q] for q in Z)<=1).only_enforce_if(u[p,1])
    for i in range(n):
        for a in E[i][4]:
            j=idx[a]; m.add(pos[j]<=pos[i])
            for p in range(P):      # 같은 자리의 두 사람 사이에는 앞뒤 관계가 있으면 안 됨
                m.add(x[j,p,0]+x[i,p,1]<=1); m.add(x[j,p,1]+x[i,p,0]<=1)
    W_=sum(u.values()); m.add(W_>=-(-sum(t)//tk))
    PP=sum(u[p,0] for p in range(P)); 
    for p in range(P-1): m.add_implication(u[p+1,0],u[p,0])
    m.minimize(W_*100000+PP*9000+T)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=limit; s.parameters.num_workers=2; s.parameters.random_seed=1
    r=s.solve(m)
    if r not in(cp_model.OPTIMAL,cp_model.FEASIBLE): return None
    st=[]
    for p in range(P):
        ws=[]
        for k in(0,1):
            if s.value(u[p,k]):
                el=[i for i in range(n) if s.value(x[i,p,k])]
                ws.append(dict(sec=sum(t[i] for i in el)/S,el=[E[i][0] for i in el],zone=sorted({E[i][2] for i in el if E[i][2] in Z})))
        if ws: st.append(ws)
    return dict(vol=vol,shifts=shifts,takt=round(takt,1),status=s.status_name(r),bound=s.best_objective_bound//100000,workers=sum(len(w) for w in st),stations=st,max_cycle=max(w['sec'] for q in st for w in q))

import math
out=[]
for sub in(PRE,POST):
    setE(sub); r=solve(int(sum(t)/tk)+3,2,25); assert r,'infeasible'; out.append(r); print(r['status'],r['bound'],r['workers'])
d={k:D[k][3] for k in JIG}
# 드럼 지그 자리: 두 사람 동시 작업 시간표 (제품은 돌리지 않음). A 앞/왼쪽, B 뒤/오른쪽
tl=[]; T0=0
def add(w,e,s0): tl.append((w,e,round(s0,1),round(s0+d[e],1))); return s0+d[e]
a=add('A','M70',0); b=add('B','M71',a); 
b2=add('B','M72',b); a=add('A','M73',b2); a4=add('A','M74',a); b5=add('B','M75',a); a=add('A','M76',max(a4,b5)); b6=add('B','M85',b5); add('B','M77',max(a,b6))
cyc=max(x[3] for x in tl)
jig=[dict(sec=round(cyc,1),el=[x[1] for x in tl if x[0]=='A'],zone=['F','L'],busy=round(sum(x[3]-x[2] for x in tl if x[0]=='A'),1)),
     dict(sec=round(cyc,1),el=[x[1] for x in tl if x[0]=='B'],zone=['G','K'],busy=round(sum(x[3]-x[2] for x in tl if x[0]=='B'),1))]
st=out[0]['stations']+[jig]+out[1]['stations']
w=sum(len(q) for q in st); mc=max(x['sec'] for q in st for x in q); ms=sum(e[3] for e in ALL); bt=sum(x[2] for x in B)
r=dict(vol=vol,shifts=shifts,takt=round(takt,1),workers=w,max_cycle=mc,main_sec=round(ms,1),bench_sec=round(bt,1),bench_workers=math.ceil(bt/(takt*.97)),bal_eff=round(ms/(w*takt),3),jig_timeline=tl,stations=st,status=[o['status'] for o in out])
json.dump(r,open(f'bal_{vol}_{shifts}.json','w'),ensure_ascii=False,indent=1)
print({k:v for k,v in r.items() if k!='stations'})
for i,q in enumerate(st): print(i+1,[(round(x['sec']),''.join(x['zone']),x['el']) for x in q])
