"""나사 검사: 물림 길이(상대 부품), 구멍 막힘, 다른 부품에 닿음, 도는 부품까지 거리. 24인치 값과 나란히."""
import cadquery as cq,json,os
from concurrent.futures import ProcessPoolExecutor
from cadquery import Vector as V
H=os.path.dirname(os.path.abspath(__file__)); S24="/mnt/project-files/dryer24/hp10/out/"
ROT=["drum_shell","drum_front_ring","drum_rear_head","drum_spider","drum_belt","drum_motor_pulley","defl_pulley","fan_impeller_FC170x80"]
C={}
def ld(d,n):
    if (d,n) not in C: C[d,n]=[s for q in cq.importers.importStep(d+n+".step").vals() for s in q.Solids()]
    return C[d,n]
def meas(d,bb,f):
    ax=V(*f["axis"]); p=V(*f["p"]); L=f["L"]; dd=f["d"]
    ring=cq.Solid.makeCylinder(dd/2+.3,L,p,ax).cut(cq.Solid.makeCylinder(dd/2,L,p,ax)); A=ring.Volume()/L
    core=cq.Solid.makeCylinder(dd/2-.35,L,p,ax); r=dict(name=f["name"])
    th=f.get("thread_into"); iv=lambda a,n:sum(a.intersect(s).Volume() for s in ld(d,n))
    r["eng"]=round(iv(ring,th)/A,1) if th else None
    r["clog"]=[n for n in(f.get("clamps") or []) if n in bb and iv(core,n)>3]
    b=core.BoundingBox(); hit=[]
    for n,x in bb.items():
        if n==th or n in(f.get("clamps") or []) or n in("evaporator","condenser"): continue
        if x[0]<b.xmax and b.xmin<x[1] and x[2]<b.ymax and b.ymin<x[3] and x[4]<b.zmax and b.zmin<x[5]:
            v=iv(core,n)
            if v>3: hit.append((n,round(v)))
    r["hit"]=hit; best=(999,None)
    for n in ROT:
        if n==th or n in(f.get("clamps") or []): continue
        x=bb[n]; c=p+ax*L
        if all(x[2*k]-40<(c.x,c.y,c.z)[k]<x[2*k+1]+40 for k in range(3)):
            m=min(core.distance(s) for s in ld(d,n)); best=min(best,(round(m,1),n))
    r["rot"]=best; return r
def job(a):
    i,which=a
    try: return meas(*(CTX[which][:2]),CTX[which][2][i])
    except Exception as e: return dict(name=CTX[which][2][i]["name"],err=repr(e)[:80])
b24={k:v["bb"] for k,v in json.load(open("/tmp/bb24.json")).items()}
CTX={"27":(H+"/parts/",{k:v["bb"] for k,v in json.load(open(H+"/parts.json")).items()},json.load(open(H+"/fasteners.json"))),"24":(S24+"parts/",b24,json.load(open(S24+"fasteners.json")))}
if __name__=="__main__":
    n=len(CTX["27"][2])
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(job,[(i,w) for w in("27","24") for i in range(len(CTX[w][2]))],chunksize=10))
    a,b=R[:n],R[n:]; out=[]; low=0
    B={y['name']:y for y in b}
    for x in a:
        y=B.get(x['name'],dict(rot=[99.],hit=[],eng=None))
        if "err" in x: print("ERR",x); continue
        fl=[]
        if x["eng"] is not None and y.get("eng") is not None and x["eng"]<y["eng"]-.3: fl.append(f"물림 {y['eng']}->{x['eng']}")
        if x["clog"] and not y.get("clog"): fl.append("막힘 "+str(x["clog"]))
        h=[q for q in x["hit"] if q[0] not in [z[0] for z in y.get("hit",[])]]
        if h: fl.append("닿음 "+str(h))
        if x["rot"][0]<6 and x["rot"][0]<y.get("rot",[99.])[0]-.3: fl.append(f"도는 부품 {y.get('rot')}->{x['rot']}")
        x["flag"]=fl; x["eng24"]=y.get("eng"); out.append(x)
        if fl: print(x["name"],*fl)
    json.dump(out,open(H+"/screws.json","w"),ensure_ascii=False,indent=0); print("나사",n,"문제",sum(bool(x["flag"]) for x in out))
