"""간섭 검사: 모든 부품 쌍 (겹침 부피), 24인치 같은 쌍의 값과 비교. python3 check27.py [부품 정규식]"""
import cadquery as cq,json,os,sys,re
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); A=H+"/parts/"; B="/mnt/project-files/dryer24/hp10/out/parts/"
def ld(d,n,c={}):
    k=d+n
    if k not in c:
        if len(c)>120: c.clear()
        v=cq.importers.importStep(d+n+".step").vals(); c[k]=[s for q in v for s in q.Solids()]
    return c[k]
def ov(d,a,b):
    t=0; bb=None
    for s in ld(d,a):
        x=s.BoundingBox()
        for u in ld(d,b):
            y=u.BoundingBox()
            if x.xmin<y.xmax and y.xmin<x.xmax and x.ymin<y.ymax and y.ymin<x.ymax and x.zmin<y.zmax and y.zmin<x.zmax:
                i=s.intersect(u); w=sum(q.Volume() for q in i.Solids())
                if w>.5: t+=w; z=i.BoundingBox(); bb=[round(v) for v in(z.xmin,z.xmax,z.ymin,z.ymax,z.zmin,z.zmax)]
    return t,bb
def f(p):
    a,b=p
    try:
        v,bb=ov(A,a,b)
        if v<2: return None
        try: o,_=ov(B,a,b)
        except Exception: o=-1
        return a,b,round(v),round(o),bb
    except Exception as e: return a,b,"err "+repr(e)[:60],0,None
if __name__=="__main__":
    P=json.load(open(H+"/parts.json")); n=sorted(P); rx=sys.argv[1] if len(sys.argv)>1 else None
    sk={"evaporator","condenser"}   # 핀 수백 장: 겉 상자로 따로 봄
    pr=[]
    for i,a in enumerate(n):
        for b in n[i+1:]:
            if rx and not(re.fullmatch(rx,a) or re.fullmatch(rx,b)): continue
            if a in sk or b in sk: continue
            x,y=P[a]["bb"],P[b]["bb"]
            if all(x[2*k]+.02<y[2*k+1] and y[2*k]+.02<x[2*k+1] for k in range(3)): pr.append((a,b))
    print(len(pr),"쌍")
    with ProcessPoolExecutor(4) as ex: r=[q for q in ex.map(f,pr,chunksize=12) if q]
    bad=[q for q in r if isinstance(q[2],str) or q[2]>max(2,1.5*q[3])]
    json.dump(dict(pairs=len(pr),all=r,bad=bad),open(H+"/interference.json","w"),ensure_ascii=False,indent=0)
    for q in sorted(bad,key=lambda q:-q[2] if not isinstance(q[2],str) else 0): print(*q)
    print("새 겹침",len(bad),"/ 24인치에도 있던 것",len(r)-len(bad))
    print("24인치에도 있는 겹침 (의도한 것인지 하나씩 볼 것; 물통 발~하우징 턱이 여기 숨어 있었음 2027-01-02):")
    for q in sorted((q for q in r if q not in bad),key=lambda q:-q[2]): print("  ",*q)
