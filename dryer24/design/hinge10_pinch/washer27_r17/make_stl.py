import cadquery as cq,shutil,os,sys,trimesh,glob
from cadquery import Vector as V
S='/root/work/w16/cad/parts/';s,O=float(sys.argv[1]),'/root/work/'+sys.argv[2]+'/';XF,RF,XT,ZS,XS=564.6,230.1,553.9,110,549.5
shutil.rmtree(O,ignore_errors=True);shutil.copytree('/root/work/w27g',O);shutil.copy('/root/work/w27r/probeo.py',O)
I=lambda n:cq.importers.importStep(S+n+'.step').val()
box=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
cyl=lambda r,x,z,y0,y1:cq.Solid.makeCylinder(r,y1-y0,V(x,y0,z),V(0,1,0))
far=box(0,480,-60,80,0,1000)
keep=box(0,XF,-60,80,0,1000).intersect(cyl(RF,343,530,-60,80).fuse(far))
ex=lambda q,n:cq.exporters.export(cq.Workplane(q),O+n+'.stl',tolerance=.03)
for n in('door_inner','glass_seal','door_bowl','glass_rest','earth_tab'):
    q=I(n)
    if n=='glass_rest': q=q.cut(box(540,600,-26,-9.7,586,616)).cut(box(540,600,-26,-9.7,444,474))      # 옛 기둥
    q=q.intersect(keep)
    for z in(530-ZS,530+ZS):
        tab=box(0,XT,-60,80,0,1000)
        if n=='door_inner': q=q.fuse(cyl(6.5,XS,z,-7.9,-6.4).intersect(tab))
        if n=='glass_rest': q=q.fuse(cyl(4,XS,z,-25,-8))
    ex(cq.Compound.makeCompound(q.Solids()),n)
for n,z in(('scr_bowlh_14',530+ZS),('scr_bowlh_-14',530-ZS)):
    m=trimesh.load(O+n+'.stl',force='mesh');c=m.bounds.mean(0);m.apply_translation((XS-c[0],0,z-c[2]));m.export(O+n+'.stl')
p=I('front_panel');bx=box(430,585.8,-5,60,230,830);ex(cq.Compound.makeCompound([p.intersect(bx).moved(cq.Location(V(0,s,0))),p.cut(bx)]),'front_panel')
for n in('door_gasket','gasket_ring_front'): ex(I(n).moved(cq.Location(V(0,s,0))),n)
