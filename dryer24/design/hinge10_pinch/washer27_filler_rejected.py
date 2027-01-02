import cadquery as cq,math,shutil,trimesh,glob
O='/root/work/w27f/';shutil.rmtree(O,ignore_errors=True);shutil.copytree('/root/work/w27r',O)
R=25.;ax,ay=597.5,-22.
p=lambda r,t:(ax+r*math.cos(math.radians(t)),ay+r*math.sin(math.radians(t)))
def sec(z0,z1):
    w=cq.Workplane('XY',origin=(0,0,z0)).moveTo(*p(8,100)).lineTo(*p(R,100)).threePointArc(p(R,132),p(R,163)).lineTo(*p(8,163)).close().extrude(z1-z0)
    a=cq.Workplane('XY',origin=(0,0,z0)).moveTo(*p(R,105)).lineTo(*p(R,140)).lineTo(p(R,140)[0],5).lineTo(p(R,105)[0],5).close().extrude(z1-z0)
    return w.union(a)
f=sec(482,578).add(sec(622,656)).add(sec(404,438)).combine()
for n in('hinge_fixed','hinge_pin'):
    pass
cq.exporters.export(f,O+'filler.stl',tolerance=.03)
for g in sorted(glob.glob(O+'*.stl')):
    m=trimesh.load(g,force='mesh');q=m.vertices;r=((q[:,0]-ax)**2+(q[:,1]-ay)**2)**.5
    k=(r<26)&(abs(q[:,2]-530)<127)
    if k.any(): print(g.split('/')[-1],[round(v) for v in(q[k][:,2].min()-530,q[k][:,2].max()-530)],round(r.min(),1))
