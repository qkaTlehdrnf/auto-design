import cadquery as cq,glob,os,math
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;L=lambda n:cq.importers.importStep(p+n+'.step').val()
D=L('drum_shell');F=L('drum_front_ring');s=L('pipe_suction');z=s.BoundingBox().zmax
if z>290:s=s.translate(V(0,0,-3))
print('관 맨 위',round(s.BoundingBox().zmax,2),'통',round(D.distance(s),2),'앞 테',round(F.distance(s),2))
for x0,x1,y0,y1 in[(436,442,130,160),(442,450,130,160),(450,470,130,160),(470,500,130,160),(500,519,130,160),(519,532,130,160),(519,532,160,196)]:
    q=s.intersect(cq.Workplane().box(x1-x0,y1-y0,100,centered=False).translate((x0,y0,220)).val())
    if q.Volume()>0: print('x%d~%d y%d~%d'%(x0,x1,y0,y1),round(D.distance(q),2))
S=L('side_panel_R');b=S.BoundingBox();print([round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
fs=[f.Center() for f in S.Faces() if f.geomType()=='CYLINDER' and f._geomAdaptor().Cylinder().Radius()<3.2 and abs(f._geomAdaptor().Cylinder().Axis().Direction().X())>.9]
print('옆판 x방향 구멍',[(round(c.y),round(c.z)) for c in fs])
import re
for f in glob.glob(p+'../parts/FAST__*'):pass
# 옆판을 지나는 막대 자리와 이웃
a=math.radians(29);r=281.2;P=V(300+r*math.sin(a),147,538-r*math.cos(a));d=V(math.cos(a),0,math.sin(a));t=(595-P.x)/d.x;print('막대가 옆판을 지나는 z',round(P.z+t*d.z,1))
