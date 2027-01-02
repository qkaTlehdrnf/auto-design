# 겹침·거리 (새 부품 ~ 본 조립체, 새 부품끼리) + 통 꺼내는 길
import cadquery as cq, os, json, sys
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get("MAIN_PARTS",H+"/../out/parts/"); B=H+"/parts/"
REM={"lint_housing","lint_filter","lint_filter_magnet","hp_module_upper"}
DOOR=("door_","glass")   # 문은 열린 채 통을 꺼냄
NEWS={f[:-5]:cq.importers.importStep(B+f).val() for f in sorted(os.listdir(B)) if f.endswith(".step")}
STEPS=[(0,0,z) for z in range(5,166,10)]+[(0,-y,165) for y in range(10,61,10)]
def ov(s,q,t,g=3):
    b=t.BoundingBox()
    if q.xmin>b.xmax+g or q.xmax<b.xmin-g or q.ymin>b.ymax+g or q.ymax<b.ymin-g or q.zmin>b.zmax+g or q.zmax<b.zmin-g: return None
    d=s.distance(t); v=0
    if d<1e-3:
        try: v=s.intersect(t).Volume()
        except Exception: v=-1
    return d,v
def job(a):
    n,p,ns=a
    try: s=cq.importers.importStep(p).val()
    except Exception as e: return [(n,"?",0,"못 읽음")]
    q=s.BoundingBox(); o=[]
    for k in ns:
        r=ov(s,q,NEWS[k])
        if r and r[0]<3: o.append((n,k,round(r[0],2),round(r[1],1)))
    if not n.startswith(DOOR) and n not in ("NEW:lint_bin","NEW:bin_magnet","NEW:bin_window"):
        for st in STEPS:
            r=ov(s,q,NEWS["lint_bin"].moved(cq.Location(cq.Vector(*st))),0)
            if r and (r[1]>.5 or r[1]<0): o.append((n,"통 꺼냄 %s"%(st,),0,round(r[1],1)))
    return o
if __name__=="__main__":
    t=[(f[:-5],D+f,list(NEWS)) for f in sorted(os.listdir(D)) if f.endswith(".step") and f[:-5] not in REM and not f.startswith("FAST__")]
    t+=[("NEW:"+k,B+k+".step",[m for m in NEWS if m>k]) for k in NEWS]
    R=[]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for r in ex.map(job,t,chunksize=2): R+=r
    c=[r for r in R if isinstance(r[3],str) or r[3]>.5 or r[3]<0]; n=sorted([r for r in R if r not in c],key=lambda r:r[2])
    json.dump(dict(clash=c,near=n),open(H+"/check_branch.json","w"),ensure_ascii=False,indent=0)
    print("겹침"); [print(" ",r) for r in c]; print("가까움"); [print(" ",r) for r in n]
