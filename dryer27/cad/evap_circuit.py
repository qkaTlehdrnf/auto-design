"""증발기 34관 회로 순서 찾기. 왼쪽 긴 머리핀 (살 0.2) 은 이웃 줄 20.5 mm 나 같은 줄 한 칸 건너 25 mm 만, 오른쪽 이음 관은 12.5 도 됨.
회로는 높이로 셋 (위 12, 가운데 10, 아래 12): 공기 몫이 같고, 모두 뒤 줄 (C) 로 들어와 앞 줄 (A) 로 나감"""
import numpy as np,itertools,json
LEAD=2.5   # 25 mm 머리핀은 20.5 mm 것보다 2.5 mm 더 나온 뒤 굽힘 (밑을 지나는 머리핀과 떨어지고, 모듈 왼쪽 벽 x181 과도 떨어지게)
PY=58.6/3; Y=[150+PY*(i+.5) for i in range(3)]; N=(11,12,11); Z=lambda r,j:145+12.5*(j-(N[r]-1)/2)
p=lambda t:np.array([Y[t[0]],Z(*t)]); d=lambda a,b:float(np.hypot(*(p(a)-p(b))))
def arc(a,b,n=41):
    m=(p(a)+p(b))/2; h=(p(a)-p(b))/2; R=np.hypot(*h); t=np.linspace(0,np.pi,n); q=m+np.outer(np.cos(t),h); x=R*np.sin(t)
    if R>12: A=np.column_stack([x+LEAD,q]); s=np.linspace(0,LEAD,9); f=lambda u:np.column_stack([s,np.tile(p(u),(9,1))]); return np.vstack([f(a),A,f(b)])
    return np.column_stack([x,q])
_g={}
def gap(e,f):
    k=(e,f) if e<f else (f,e)
    if k not in _g: A,B=arc(*e),arc(*f); _g[k]=float(np.sqrt(((A[:,None]-B[None])**2).sum(-1)).min())-5.
    return _g[k]
E=lambda a,b:(min(a,b),max(a,b))
def solve(T,ins,outs,G=1.5):
    L=[E(a,b) for a,b in itertools.combinations(T,2) if (a[0]!=b[0] and d(a,b)<21) or (a[0]==b[0] and abs(a[1]-b[1])==2)]
    Rr=[E(a,b) for a,b in itertools.combinations(T,2) if d(a,b)<21]; best=[1e9,None]
    def match(left,M):
        if not left: yield list(M); return
        a=left[0]
        for e in L:
            if a in e and all(x in left for x in e) and all(gap(e,f)>=G for f in M):
                M.append(e); yield from match([x for x in left if x not in e],M); M.pop()
    for M in match(sorted(T),[]):
        mate={}; [mate.update({a:b,b:a}) for a,b in M]
        def go(cur,path,R,c):
            if c>=best[0]: return
            if len(path)==len(T):
                if cur in outs: best[:]=[c,(list(path),list(R))]
                return
            for e in Rr:
                if cur in e:
                    n=e[0] if e[1]==cur else e[1]
                    if n in path or mate[n] in path or not all(gap(e,f)>=G for f in R): continue
                    w=1 if 20<d(*e)<21 else 1.6 if d(*e)<13 else 2.5
                    w+=.4*max(0,n[0]-cur[0])   # 뒤로 돌아가기는 덜 좋음
                    go(mate[n],path+[n,mate[n]],R+[e],c+w)
        for s in ins:
            if mate[s] is not None: go(mate[s],[s,mate[s]],[],0)
    return best
def bands():
    lo=[(0,j) for j in range(4)]+[(1,j) for j in range(4)]+[(2,j) for j in range(4)]
    mi=[(0,j) for j in range(4,7)]+[(1,j) for j in range(4,8)]+[(2,j) for j in range(4,7)]
    hi=[(0,j) for j in range(7,11)]+[(1,j) for j in range(8,12)]+[(2,j) for j in range(7,11)]
    return dict(아래=(lo,[(2,0),(2,1),(2,2)],[(0,0)]),가운데=(mi,[(2,j) for j in(4,5,6)],[(0,j) for j in(4,5,6)]),위=(hi,[(2,10)],[(0,10),(0,9)]))
if __name__=="__main__":
    out={}; AL,AR=[],[]
    for k,(T,i,o) in bands().items():
        c,s=solve(T,i,o); print(k,c)
        if s is None: continue
        P,R=s; H=[E(P[q],P[q+1]) for q in range(0,len(P),2)]; AL+=H; AR+=R; out[k]=P
        print("  ","ABC"[P[0][0]]+str(P[0][1]),"들어옴; 순서"," ".join("ABC"[r]+str(j) for r,j in P)); print("   머리핀",[round(d(*e),1) for e in H],"이음 관",[round(d(*e),1) for e in R])
    for n,S in(("머리핀",AL),("이음 관",AR)): print(n,len(S),"개, 굽힘끼리 가장 좁은 틈",round(min(gap(a,b) for a,b in itertools.combinations(S,2)),2))
    json.dump(out,open("/mnt/project-files/dryer27/cad/evap_circuit.json","w"))
