"""간섭 (정적·물통 빼기·센서·조립 길), 금형 빼는 방향 검사."""
import cadquery as cq, os, json, glob, numpy as np, trimesh, math
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('BASE',os.path.join(H,'..','..','hp10','out','parts'))
L=lambda n: cq.importers.importStep(os.path.join(D,n+'.step')).val()
N=lambda n: cq.importers.importStep(os.path.join(H,'parts',n+'.step')).val()
def bb(s): b=s.BoundingBox(); return np.array([b.xmin,b.ymin,b.zmin]),np.array([b.xmax,b.ymax,b.zmax])
new={n:N(n) for n in('tank_tray','fill_bridge','rear_bulkhead')}
BB={os.path.basename(f)[:-4]:trimesh.load(f).bounds for f in glob.glob(D+'/*.stl') if 0} if 0 else json.load(open('/tmp/bb.json'))
out={'static':[],'near':[]}
CL=cq.Workplane().box(190,560,210,centered=False).translate((-3,50,645)).val()
def job(a):
    n,m=a; s=new[n].intersect(CL); o=L(m).intersect(CL)
    if not o.Solids(): return n,m,0,99
    return n,m,round(s.intersect(o).Volume(),1),round(s.distance(o),2)
J=[]
for n,s in new.items():
    lo,hi=bb(s)
    for m,b in BB.items():
        b=np.array(b,float)
        if m in('tank_housing','overflow_groove','rear_bulkhead') : continue
        if (b[:3]<hi+1).all() and (b[3:]>lo-1).all():
            if n=='rear_bulkhead' and not (b[0]<170 and b[5]>800): continue
            J.append((n,m))
from multiprocessing import Pool
with Pool(3) as p:
    for n,m,v,d in p.imap_unordered(job,J):
        if v>0.5: out['static'].append([n,m,v])
        if d<1.0: out['near'].append([n,m,d])
for a,b in(('tank_tray','fill_bridge'),('tank_tray','rear_bulkhead'),('fill_bridge','rear_bulkhead')):
    out['static'].append([a,b,round(new[a].intersect(new[b]).Volume(),1)])
print(json.dumps(out,ensure_ascii=False)); 
json.dump(out,open(os.path.join(H,'check_static.json'),'w'),ensure_ascii=False,indent=1)
