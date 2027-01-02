# 넓힌 통의 겉 상자가 들어가고 나오는지 (문은 열림). 톱니·모터·통 센서는 옮긴다고 보고 뺌
import cadquery as cq,glob,os,sys
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); D=H+"/../out/parts/"; V=cq.Vector
def bx(x0,x1,z0,z1,y0=7,y1=39): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C={"왼쪽만 넓힘 x130~434, 높이 257~350":(130,434,257,350),"양쪽 x130~470":(130,470,257,350)}
SKIP=("lint_housing","lint_filter","lint_filter_magnet","hp_module_upper")
def job(f):
    k=os.path.basename(f)[:-5]
    for t in range(4):
        try: s=cq.importers.importStep(f).val(); break
        except Exception: s=None
    if s is None: return [("못 읽음",k,0,0)]
    q=s.BoundingBox(); o=[]
    if q.ymin>39.5 or q.zmax<250 or q.zmin>640: return o
    for n,(a,b,c,d) in C.items():
        g=bx(a,b,c,d)
        for st in [(0,0)]+[(0,z) for z in range(10,211,20)]+[(-y,210) for y in range(10,61,10)]:
            if st!=(0,0) and k.startswith(("door_","glass")): continue
            v=s.intersect(g.moved(cq.Location(V(0,st[0],st[1])))).Volume()
            if v>.5: o.append((n,k,st,round(v,1)))
    return o
if __name__=="__main__":
    fs=[f for f in glob.glob(D+"*.step") if os.path.basename(f)[:-5] not in SKIP and not os.path.basename(f).startswith("FAST__")]+[H+"/parts/hp_module_upper.step",H+"/parts/lint_housing.step"]
    R={}
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for r in ex.map(job,fs,chunksize=4):
            for n,k,st,v in r: R.setdefault((n,k),[]).append((st,v))
    print("본 부품",len(fs)); [print(k,v[:3],"... 모두",len(v)) for k,v in sorted(R.items())]
    for n,(a,b,c,d) in C.items():
        L=(b-a-3.2)*30.4*(d-c-3.2)/1e6-.05; print(n,"속 약 %.2f L (손잡이 자리 0.05 뺌)"%L,"| 5 kg 몇 번치:",{r:round(L*r/1.57,1) for r in(20,30,40,60)},"| 20번에 필요한 눌림 %.0f kg/m3"%(31.4/L))
