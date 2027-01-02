# 밀림 받이 물림 꼴: 발에 앞으로 2 물린 혀 + 혀에 미끄러져 끼는 POM 받이 (생산기술 01-02)
import cadquery as cq,math,os,glob
R='/mnt/project-files/dryer24/costcut/R_roller5/parts/';O=os.path.dirname(os.path.abspath(__file__))+'/'
B='/mnt/project-files/dryer24/hp10/out/parts/'
L=lambda p:cq.importers.importStep(p).val()
def box(r0,r1,t0,t1,y0,y1): return cq.Workplane('XY').box(r1-r0,y1-y0,t1-t0,centered=False).translate((r0,y0,t0)) # r=x, t=z
def prof(pts,t0,t1): # (r,y) 다각형을 t 방향으로
    return cq.Workplane('XY').polyline(pts).close().extrude(t1-t0).translate((0,0,t0))
def place(w,s): # s=+1 오른쪽, 반지름 방향 52.5도
    a=math.radians(37.5)
    w=w.rotate((0,0,0),(0,1,0),math.degrees(a)) # x->(cos,−sin) in x,z
    w=w.translate((300,0,538))
    return w if s>0 else w.mirror('YZ',(300,0,0))
_R=lambda r,y,t=.3:cq.selectors.BoxSelector((r-t,y-t,-9),(r+t,y+t,9))
tongue=prof([(272,579.8),(283,579.8),(288,581.8),(296,581.8),(296,584.8),(288,584.8),(283,582.8),(272,582.8)],-5,5)
for r_,y_,q_ in((283,579.8,5),(288,581.8,2),(283,582.8,2),(288,584.8,5)): tongue=tongue.edges(_R(r_,y_)).fillet(q_)  # 안쪽 R2, 바깥 R5
pad=box(273,278,-8,8,566,576).union(box(273,282.5,-8,8,576,584.6))
pad=pad.cut(box(270,284,-5.2,5.2,579.6,583.0)).cut(box(270,284,-3,3,582.9,585))
pad=pad.union(prof([(278,576.0),(293.5,578.9),(293.5,580.4),(278,577.5)],-3,3)).union(box(290.5,293.5,-1.5,1.5,580.2,582.4)) # 꼬리 손가락과 혹
pad=pad.cut(box(281.2,284,5.05,9,581.5,585)).cut(box(281.2,284,-9,-5.05,581.5,585))
hole=cq.Workplane('XZ',origin=(292,0,0)).circle(2.4).extrude(-620)
out={}
for s,n in((1,'R'),(-1,'L')):
    f=cq.Workplane(obj=L(R+f'rear_roller_bracket_{n}.step'))
    ff=[q for q in f.val().Faces() if q.geomType()=='PLANE' and abs(q.Center().y-581.8)<.01 and q.normalAt().y<-.9]
    f=cq.Workplane(obj=cq.Solid.extrudeLinear(max(ff,key=lambda q:q.Area()),cq.Vector(0,3,0)))  # 테두리에 남은 0.01 껍질을 지운 통판 3.0
    f2=f.cut(place(box(281,288,-8,8,570,590),s)).union(place(tongue,s)).cut(place(hole,s))
    p=place(pad,s)
    cq.exporters.export(f2,O+f'rear_roller_bracket_{n}.step');cq.exporters.export(p,O+f'rear_thrust_pad_{n}.step')
    print(n,'foot',f2.val().isValid(),len(f2.solids().vals()),'pad',p.val().isValid(),len(p.solids().vals()),round(p.val().Volume()))
    V=lambda a,b:round(a.intersect(b).Volume(),2)
    P=p.val();F=f2.val();print(' pad~foot',V(P,F),round(P.distance(F),2))
    for q in [R+'rear_bulkhead.step']+[R+f'rear_roller_bracket_{k}_{n}.step' for k in 'ac']+[R+f'rear_roller_weldnut_{n}_{i}.step' for i in(1,2,3)]+[R+f'scr_rear_roller_{n}_{i}.step' for i in(1,2,3)]+[R+f'rear_roller_{n}.step',R+f'rear_wall_doubler_{n}.step']+[x for x in glob.glob(B+'drum_*.step') if any(k in x for k in('shell','rear','back','disc'))]:
        o=L(q);print('  ',os.path.basename(q),'pad',V(P,o),round(P.distance(o),2),'foot',V(F,o),round(F.distance(o),2))
