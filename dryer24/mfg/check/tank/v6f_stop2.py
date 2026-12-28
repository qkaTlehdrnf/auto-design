# 틈을 메운 턱으로 플로트 통을 돌려 보고, 옆 벽까지 틈과 걸리는 넓이를 잰다
import cadquery as cq,math
R='/mnt/project-files/dryer24/design/step_tank/'; CX,CY,T=42,308,842
L=lambda f:cq.importers.importStep(R+f).val()
bx=cq.Workplane('XY').box(70,70,40,centered=(True,True,False)).translate((CX,CY,803)).val()
a=L('tank_body.step').intersect(bx); b=L('cand_6f/tank_body.step').intersect(bx)
def sct(r0,r1,a0,a1,z0,z1):
    P=[(CX+30*math.cos(math.radians(t)),CY+30*math.sin(math.radians(t))) for t in(a0,(a0+a1)/2,a1)]
    s=cq.Workplane('XY',origin=(0,0,z0)).polyline([(CX,CY)]+P).close().extrude(z1-z0).val()
    q=lambda r:cq.Workplane('XY',origin=(CX,CY,z0)).circle(r).extrude(z1-z0).val(); return s.intersect(q(r1)).cut(q(r0))
full=sct(16.35,20,-25.5,-13.5,T-8.4,T-3); gap=full.cut(b)
print('턱 위 빈 틈',[(round(s.Volume(),2),[round(v,2) for v in(s.BoundingBox().zmin,s.BoundingBox().zmax)]) for s in gap.Solids()])
fx=b.fuse(gap)
tab=b.cut(a); near=a.intersect(cq.Workplane('XY').box(70,70,3.0,centered=(True,True,False)).translate((CX,CY,833.65)).val())
print('턱 높이 (z833.65~836.65) 에서 다른 벽까지',round(tab.distance(near),2) if near.Volume()>.01 else '없음')
V=cq.Vector
for n in('tank_float_insert.step','tank_float3_insert.step'):
    i=L(n); print(n,[round(v,1) for v in(i.BoundingBox().zmin,i.BoundingBox().zmax)])
    for nm,B in(('6e',a),('6f',b),('메운 것',fx)):
        o={}
        for g in(-14,-6,-3,-2,-1,0,1,2,3,15,30,45,60,75,88,89,90,91,92,93,96):
            v=B.intersect(i.rotate(V(CX,CY,0),V(CX,CY,1),g)).Volume()
            if v>.02: o[g]=round(v,2)
        print(' ',nm,o,flush=True)
    j=i.rotate(V(CX,CY,0),V(CX,CY,1),90)
    print('  90도에서 위로 빼기 (겹침)',{nm:[round(B.intersect(j.translate(V(0,0,d))).Volume(),2) for d in(1,2,3,4,6,8)] for nm,B in(('6f',b),('메운 것',fx))},flush=True)
