"""앞에서 문을 열고 경첩 받침을 조이는 자리 찾기: Ø12 공구 길 120 mm, 문 각도별"""
import cadquery as cq,itertools
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(f'step_d2/{n}.step').vals())
door=['door_lens','door_trim','door_ring','door_bowl','door_gasket','hinge_door']; D=[L(n) for n in door]; F=L('hinge_fixed')
A=cq.Vector(525,-22,0);B=cq.Vector(525,-22,1)
for ang in(90,110,125):
    for sg in(1,-1):
        R=[d.rotate(A,B,sg*ang) for d in D]
        if cq.Compound.makeCompound(R).BoundingBox().ymin>-200: continue
        for x in(515,520,525,530,535):
            row=[]
            for dz in(0,42,50,66,72,80,90):
                t=cq.Solid.makeCylinder(6,150,cq.Vector(x,-3.5,530+dz),cq.Vector(0,-1,0))
                row.append((dz,round(min(t.distance(r) for r in R+[F]),1)))
            print(ang,x,row)
C=[L(n) for n in door]
for x in(515,520,525,530,535):
    print('닫힘: 머리 Ø10 높이 6',x,[(dz,round(min(cq.Solid.makeCylinder(5,6,cq.Vector(x,0,530+dz),cq.Vector(0,-1,0)).distance(c) for c in C),1)) for dz in(42,50,66,72,80,90)])
