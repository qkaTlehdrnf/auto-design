"""앞 칸막이 단열 폼 F1 자리 검사: 고리 r195~273 (중심 300,538) 에서 실제 붙일 수 있는 면적. 각 부품이 폼 층 (y f-T~f) 을 지나는 자리를 뺀다."""
import trimesh,glob,os,numpy as np,sys,json
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.affinity import translate
D='/mnt/project-files/dryer24/hp10/out/parts/'; C=Point(300,538); T=5.
ring=lambda a,b:C.buffer(b,128).difference(C.buffer(a,128))
def sec(m,y):
    s=m.section(plane_origin=[0,y,0],plane_normal=[0,1,0])
    if s is None: return None
    tf=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,y],[0,0,0,1.]])
    p,back=s.to_2D(to_2D=tf); 
    q=unary_union([g.buffer(0) for g in p.polygons_full]); return q
b=trimesh.load(D+'front_bulkhead.stl'); print('bulkhead',b.bounds.round(1).tolist())
for y in (31,33,35,38,40,41.3,41.6,42,45,50):
    q=sec(b,y); print(y,None if q is None else (round(q.area/1e6,4),'고리 안',round(q.intersection(ring(195,273)).area/1e6,4)))
f=float(sys.argv[1]) if len(sys.argv)>1 else 41.
F=sec(b,f+.5).intersection(ring(195,273)); print('판이 있는 고리',round(F.area/1e6,4))
hit={}
for p in sorted(glob.glob(D+'*.stl')):
    n=os.path.basename(p)[:-4]
    if n=='front_bulkhead': continue
    m=trimesh.load(p)
    if m.bounds[0][1]>f or m.bounds[1][1]<f-T: continue
    qs=[sec(m,y) for y in np.linspace(f-T+.05,f-.05,8)]; q=unary_union([x for x in qs if x is not None])
    i=q.intersection(F)
    if i.area>1: hit[n]=q; print('  ',n,round(i.area),'mm2',[round(v) for v in i.bounds])
bl=unary_union([q.buffer(3) for q in hit.values()]); A=F.difference(bl); print('붙일 수 있는 면적 (부품 둘레 3 mm 빼고)',round(A.area/1e6,4),'m2')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(7,7))
def dr(g,c):
    for x in getattr(g,'geoms',[g]):
        if x.is_empty: continue
        ax.fill(*x.exterior.xy,color=c); [ax.fill(*h.xy,color='w') for h in x.interiors]
dr(sec(b,f+.5),'#ddd'); dr(A,'#e8a020'); [dr(q,'#333') for q in hit.values()]; ax.set_aspect('equal'); plt.savefig('/root/mfg/check/foam/f1.png',dpi=70)
