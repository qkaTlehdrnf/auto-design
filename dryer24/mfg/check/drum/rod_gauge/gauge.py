# 드럼~흡입관 틈 막대 (공장·서비스 한 벌). 원점 = 고리 앞면 가운데, +x 가 안쪽(끝). 고리는 축에 직각, 방향 표시 필요 없음
import cadquery as cq,glob,os,math
V=cq.Vector;OUT=os.path.dirname(os.path.abspath(__file__))+'/'
L=194.0
def cyl(d,a,b): return cq.Workplane('YZ').workplane(offset=a).circle(d/2).extrude(b-a)
def gauge(d=6.0,ring=14.0):
    tip=cyl(d,L-25,L).faces('>X').edges().fillet(1.5)
    return cyl(6,-3,L-25).union(tip).union(cyl(ring,-4,0).edges('>X').fillet(.5)).union(cyl(12,-64,-4).edges('<X').fillet(2)).clean()
g=gauge();cq.exporters.export(g,OUT+'rod_gauge_6.step')
p='/mnt/project-files/dryer24/hp10/out/parts/'
S={n:cq.importers.importStep(p+n+'.step').val() for n in('side_panel_R','drum_shell','pipe_suction','hp_pallet','pipe_discharge','service_port')}
T=V(436,143,291)
def place(h,s,back=0):   # h = 옆판 바닥면(x597) 에서 막대 축이 지나는 점, s = 가운데 줄로 고리 앞면이 옆판에서 떨어진 거리
    u=(T-h).normalized();o=h-u*s
    pl=cq.Plane(origin=o.toTuple(),xDir=u.toTuple(),normal=(u.cross(V(0,1,0))).normalized().toTuple())
    return g.val().moved(cq.Location(pl)),u
for dz in(-1.0,0,1.0):
    h=V(597,147,383+dz)
    lo,hi=0.,12.
    for _ in range(11):       # 고리가 옆판에 막 닿는 자리
        m=(lo+hi)/2;s,u=place(h,m)
        c=s.intersect(cq.Solid.makeBox(60,60,80,V(590,117,345)));v=c.intersect(S['side_panel_R']).Volume()
        if v>0.02: lo=m
        else: hi=m
    s,u=place(h,hi);end=L-hi;past=end-(T-h).Length
    print('구멍 안 치우침 z',dz,'각도',round(math.degrees(math.asin(-u.z)),1),'고리~옆판 가운데 줄',round(hi,2),'옆판 면에서 끝까지',round(end,1),'좁은 곳을 지난 길이',round(past,1),{n:round(s.distance(q),2) for n,q in S.items()},flush=True)
