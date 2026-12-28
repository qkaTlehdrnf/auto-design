"""적은 물량용 셀: 한 사람이 이어진 자리 여러 곳 + 작업대 일을 맡음. 드럼 지그는 두 사람이 138초 함께. 사람마다 이동 10초/대."""
import sys,json
from ortools.sat.python import cp_model
from process import E,B
JIG=['M70','M71','M72','M73','M74','M75','M76','M82']; JT=137.8; WALK=10
PRE=[e for e in E if e[0]<'M70']; POST=[e for e in E if e[0]>='M80' and e[0] not in JIG or e[0][0] in 'TP']
def topo(sub):
    k={e[0] for e in sub}; out=[]; done=set()
    while len(out)<len(sub):
        for e in sub:
            if e[0] not in done and all(p in done or p not in k for p in e[4]): out.append(e); done.add(e[0]); break
    return out
seq=[(e[0],e[3]) for e in topo(PRE)]+[('JIG',JT)]+[(e[0],e[3]) for e in topo(POST)]; J=[s[0] for s in seq].index('JIG')
def solve(takt,W):
    m=cp_model.CpModel(); n=len(seq); S=10
    st=[m.new_int_var(0,n,'') for _ in range(W+1)]  # 사람 w 의 본선 구간 [st[w],st[w+1])
    m.add(st[0]==0); m.add(st[W]==n); T=m.new_int_var(0,int(takt*S),'')
    x={(i,w):m.new_bool_var('') for i in range(n) for w in range(W)}
    for i in range(n):
        m.add_exactly_one(x[i,w] for w in range(W)) if i!=J else m.add(sum(x[i,w] for w in range(W))==2)
        for w in range(W-1 if False else W):
            pass
    pos=[m.new_int_var(0,W-1,'') for _ in range(n)]
    for i in range(n):
        if i!=J:
            for w in range(W): m.add(pos[i]==w).only_enforce_if(x[i,w])
    a=pos[J]
    for w in range(W):
        for v in range(W):
            if v!=w+1 and v>w: m.add(x[J,w]+x[J,v]<=1)
        m.add(a==w).only_enforce_if([x[J,w]]+([x[J,w+1]] if w+1<W else []))
    for i in range(n-1):
        if i!=J: m.add(pos[i]<=pos[i+1])
        else: m.add(pos[J+1]>=pos[J]+1)
    y={(b,w):m.new_bool_var('') for b in range(len(B)) for w in range(W)}
    for b in range(len(B)): m.add_exactly_one(y[b,w] for w in range(W))
    for w in range(W): m.add(sum(int(seq[i][1]*S)*x[i,w] for i in range(n))+sum(int(B[b][2]*S)*y[b,w] for b in range(len(B)))+WALK*S<=T)
    m.minimize(T); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=25; r=s.solve(m)
    if r not in(2,4): return None
    return s.value(T)/S,s.status_name(r),[[seq[i][0] for i in range(n) if s.value(x[i,w])]+[B[b][0] for b in range(len(B)) if s.value(y[b,w])] for w in range(W)]
print('본선',round(sum(s[1] for s in seq)),'작업대',round(sum(b[2] for b in B)))
res={}
for W in (3,4,5,6,7,8,9,10,11,12):
    r=solve(1200,W)
    if r:
        cap=245*450*60*.85/r[0]; res[W]=dict(cycle=r[0],status=r[1],cap=int(cap),jobs=r[2]); print(W,'명 사이클',r[0],r[1],'연',int(cap),'대, 대당 인건비',round(W*1960*28/cap,1))
json.dump(res,open('cell.json','w'),ensure_ascii=False,indent=1); print(json.dumps(res.get(7) or {},ensure_ascii=False))
