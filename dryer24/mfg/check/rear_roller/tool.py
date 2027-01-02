import cadquery as cq,math,json,glob,os
B='/mnt/project-files/dryer24/hp10/branch_roller/parts/';D='/mnt/project-files/dryer24/hp10/out/parts/'
V=cq.Vector
N={os.path.basename(f)[:-5]:cq.importers.importStep(f).val() for f in glob.glob(B+'*.step')}
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
m=0
for n in sorted(N):
    print(n,bb(N[n]),round(N[n].Volume()/1000,2),'cm3')
# 나사 공구 길: 머리에서 앞으로, 드럼 없음
out=['drum_shell','drum_rear_head']
O={}
for f in glob.glob(D+'*.step'):
    n=os.path.basename(f)[:-5]
    try: s=cq.importers.importStep(f).val();b=s.BoundingBox()
    except Exception: continue
    if b.zmax>250 and b.zmin<450 and b.ymax>430 and b.ymin<600: O[n]=(s,b)
for n in sorted(N):
    if not n.startswith('scr'): continue
    b=N[n].BoundingBox();x,z=(b.xmin+b.xmax)/2,(b.zmin+b.zmax)/2
    for r,L in((5,120),(9,120)):
        t=cq.Solid.makeCylinder(r,L,V(x,b.ymin-.1-L,z),V(0,1,0))
        h=[k for k in N if k not in(n,) and t.distance(N[k])<.3]
        h2=[k for k,(s,q) in O.items() if k not in('bearing_housing','bearing_doubler','drum_spider','drum_hub','rear_bulkhead') and not(q.xmin>x+r+1 or q.xmax<x-r-1 or q.zmin>z+r+1 or q.zmax<z-r-1 or q.ymin>b.ymin) and t.distance(s)<.3]
        print(n,round(x,1),round(z,1),'머리 y',round(b.ymin,1),'공구 Ø',2*r,h,h2)
