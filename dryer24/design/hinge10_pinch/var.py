# 막이 가운데 (높이 ±31): 경사면 x<591 은 a mm, 코 x591~596 은 b mm 낮춤. 앞판 턱 낮춤 높이 L (0 = 지금)
import sys,os
a,b,L,sx,sy=map(float,sys.argv[1:6]);DI=tuple(map(float,sys.argv[6].split(',')));AM=int(sys.argv[7]);os.chdir('/root/work/h27n');sys.path.insert(0,'.');sys.argv=['x','12','mid','A','12']
import pg,probe,trimesh,cadquery as cq
D='/mnt/project-files/dryer27/cad/door540/';M=dict(pg.M);pid=os.getpid()
def mesh(s,n): f=f'/tmp/{n}{pid}.stl';cq.exporters.export(cq.Workplane(s),f,tolerance=.03);return trimesh.load(f,force='mesh')
g=cq.importers.importStep(D+'finger_guard.step').val();low=g
bx=lambda x0,x1,y0,y1,h:cq.Workplane().box(x1-x0,y1-y0,2*h,centered=False).translate((x0,y0,530-h)).val()
for x0,x1,d in((532,591,a),(591,596,b)):
    if d: low=low.cut(g.intersect(bx(x0,x1,-34,6,31)).cut(g.translate(cq.Vector(0,d,0))))
M['finger_guard']=mesh(low,'g')
if L: M['front_panel']=mesh(cq.importers.importStep(D+'front_panel.step').val().cut(bx(530,575,-20,3,L)),'f')
from shapely.geometry import LineString;from shapely.ops import unary_union;from shapely.affinity import translate
S=lambda m,z:unary_union([LineString(l[:,:2]) for l in m.section(plane_origin=(0,0,z),plane_normal=(0,0,1)).discrete if len(l)>1])
gap=min(translate(S(M['door_ring'],530+z+.3),1.1,.8).distance(S(M['finger_guard'],530+z+.3)) for z in(-26,-10,0,26))
probe.H,probe.HZ=.5,1.0;sh=(sx,sy,-.9) if sx or sy else (0,0,0)
print('경사',a,'코',b,'턱',L,sh,'틈',round(gap,2),[(w,d,n,min(q),max(q),[round(float(v),1) for v in at]) for w,d,n,q,at in probe.run(M,pg.door,(597.5,-22.),530.,AM,half=126,dias=DI,reach=40,back=5.6,shift=sh,step=1.0) if n],flush=True)
