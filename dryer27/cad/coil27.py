"""증발기·응축기 관 (핀 빼고) 이 이웃 부품과 겹치는지. check27 이 빼 놓은 두 부품을 봄. 24인치 값과 나란히"""
import cadquery as cq,json,os
from concurrent.futures import ProcessPoolExecutor
H="/mnt/project-files/dryer27/cad/"; D={"27":H+"parts/","24":"/mnt/project-files/dryer24/hp10/out/parts/"}
def ld(d,n): return [s for q in cq.importers.importStep(D[d]+n+".step").vals() for s in q.Solids()]
def job(a):
    d,c=a; S=[s for s in ld(d,c) if not(s.BoundingBox().xmax-s.BoundingBox().xmin<.5)]; out=[]
    P={n:None for n in json.load(open(H+"parts.json"))}; bb=cq.Compound.makeCompound(S).BoundingBox(); self=0
    tb=[(s,s.BoundingBox()) for s in S]
    hit=lambda a,b:a.xmin<b.xmax and b.xmin<a.xmax and a.ymin<b.ymax and b.ymin<a.ymax and a.zmin<b.zmax and b.zmin<a.zmax
    for i,(s,x) in enumerate(tb):
        for u,y in tb[i+1:]:
            if hit(x,y): self+=sum(q.Volume() for q in s.intersect(u).Solids())
    for n in P:
        if n==c: continue
        try: T=ld(d,n)
        except Exception: continue
        v=0
        for u in T:
            y=u.BoundingBox()
            if not hit(bb,y): continue
            for s,x in tb:
                if hit(x,y): v+=sum(q.Volume() for q in s.intersect(u).Solids())
        if v>1: out.append((n,round(v)))
    return d,c,"자기끼리 mm3",round(self),out,"몸 수",len(S)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(job,[(d,c) for c in("evaporator","condenser") for d in("27","24")]): print(*r,flush=True)
