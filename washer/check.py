"""정적 간섭 + 매달린 묶음 흔들림 간섭. 부품 쌍을 4개 프로세스로 나눠 셈."""
import cadquery as cq, occvol,json,sys,itertools,os
from multiprocessing import Pool
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); S={}
def L(n):
    if n not in S: S[n]=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val()
    return S[n]
def bb(s,d=(0,0,0)): b=s.BoundingBox(); return (b.xmin+d[0],b.xmax+d[0],b.ymin+d[1],b.ymax+d[1],b.zmin+d[2],b.zmax+d[2])
def hit(a,b,g=0): return all(a[i]-g<b[i+1] and b[i]-g<a[i+1] for i in (0,2,4))
def vol(a,b,d=(0,0,0)):
    A=L(a); B=L(b).translate(cq.Vector(*d)) if any(d) else L(b)
    if not hit(bb(A),bb(B)): return 0
    try: r=A.intersect(B); return r.Volume() if r and r.Solids() else 0
    except Exception: return -1
def stat(p): return p,vol(*p)
# 흔들림 상자 (동역학 dyn.json 의 과도 최대 + 여유): x ±18, y ±8, z -22(빨래·물 처짐)/+14
MV=[(18,0,0),(-18,0,0),(0,8,0),(0,-8,0),(0,0,14),(0,0,-22),(13,5,10),(-13,5,10),(13,-5,-16),(-13,-5,-16)]
def mov(p):
    f,m=p; w=[]
    for d in MV:
        v=vol(f,m,d)
        if v>1 or v<0: w.append((d,round(v)))
    return p,w
if __name__=='__main__':
    ns=list(J); pairs=list(itertools.combinations(ns,2))
    F=[n for n in ns if J[n]['g'] in 'FDW']; M=[n for n in ns if J[n]['g'] in 'MR' and not(J[n]['g']=='R' and n not in('pulley',))]
    with Pool(4) as po:
        r=[x for x in po.imap_unordered(stat,pairs,16) if x[1]>1 or x[1]<0]
        q=[x for x in po.imap_unordered(mov,[(f,m) for f in F for m in M],8) if x[1]]
    print('정적 간섭',len(r)); [print(' ',a,round(v)) for a,v in sorted(r,key=lambda x:-x[1])]
    print('흔들림 간섭',len(q)); [print(' ',a,v) for a,v in q]
    json.dump(dict(static=[[*a,v] for a,v in r],moving=[[*a,v] for a,v in q],box=MV),open(H0+'/cad/check.json','w'),ensure_ascii=False,indent=1)
