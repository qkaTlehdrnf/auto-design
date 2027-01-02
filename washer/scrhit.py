"""나사 (머리 포함) 와 모든 부품의 겹침, 1 mm3 부터. 나사가 잡는 부품 (clamp) 은 몸통 구멍이 뚫려 있고, 박히는 부품 (into) 만 뺌. check.py 가 안 보는 몫"""
import contextlib,io,occvol
with contextlib.redirect_stdout(io.StringIO()): import build as b
def bb(s): q=s.BoundingBox(); return (q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)
B={n:bb(p['s']) for n,p in b.P.items()}; o=[]; n2=0
SB=[(s,bb(s['s'])) for s in b.SCR]
for i,(s,x) in enumerate(SB):
    for n,y in B.items():
        if n==s['into'] or not all(x[k]<y[k+1] and y[k]<x[k+1] for k in(0,2,4)): continue
        n2+=1; r=s['s'].intersect(b.P[n]['s']); v=r.Volume() if r and r.Solids() else 0
        if v>1: o.append((round(v,1),s['name'],n,'잡는 부품' if n in s['clamp'] else ''))
    for t,y in SB[i+1:]:
        if all(x[k]<y[k+1] and y[k]<x[k+1] for k in(0,2,4)):
            r=s['s'].intersect(t['s']); v=r.Volume() if r and r.Solids() else 0
            if v>1: o.append((round(v,1),s['name'],t['name'],'나사끼리'))
print('본 쌍',n2,'겹침 (>1 mm3)',len(o)); [print(' ',q) for q in sorted(o,reverse=True)]
