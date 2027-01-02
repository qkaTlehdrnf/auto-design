import cadquery as cq
D='/mnt/project-files/dryer24/hp10/out/parts/';r=lambda n:cq.importers.importStep(D+n+'.step').val()
u=r('hp_module_upper');print(len(u.Solids()),u.Volume())
o={n:r(n) for n in('hp_module_lower','module_seal_gasket','capillary','capillary_tube') if __import__('os').path.exists(D+n+'.step')}
c=u.intersect(cq.Solid.makeBox(30,600,30,cq.Vector(437.5,0,230)))
for s in c.Solids():
    b=s.BoundingBox()
    if b.ylen<30: print('팔 후보',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],round(s.Volume()),[(n,round(s.distance(q),2)) for n,q in o.items()])
import glob
for f in glob.glob(D+'*cap*')+glob.glob(D+'scr_bhr*')+glob.glob(D+'*earth*'): print(f.split('/')[-1],end=' ')
