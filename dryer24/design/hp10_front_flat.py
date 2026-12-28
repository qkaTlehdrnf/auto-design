"""10 kg 평평한 앞판 + 앞으로 3 mm 나온 덧판 (생산기술 6가지 반영). 입력 d17h, 출력 dh3"""
import cadquery as cq,os,trimesh
from cadquery import Vector as V
i=lambda n:cq.importers.importStep(n).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda d,x,z,y0=-10,h=30:cq.Solid.makeCylinder(d/2,h,V(x,y0,z),V(0,1,0))
os.makedirs('dh3',exist_ok=True)
def out(n,s):
    s=s.clean() if n!='front_panel' else s
    v,t=s.tessellate(.03,.06); m=trimesh.Trimesh([p.toTuple() for p in v],t); m.merge_vertices(); q=s.BoundingBox()
    print(n,s.isValid(),len(s.Solids()),round(s.Volume()/1e3,2),round(m.volume/1e3,2),m.is_watertight,[round(k,1) for k in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
    cq.exporters.export(cq.Workplane().add(s),f'dh3/{n}.step'); cq.exporters.export(cq.Workplane().add(s),f'dh3/{n}.stl',tolerance=.03,angularTolerance=.06); return s
b=i('d17h/body.step'); f=b.intersect(B(-1,601,-4,9,19,842)); f=f.fuse(B(583,591,0,.8,781.5,834.5))
f=f.cut(B(579,583,-1,3,782,834))
for a in((4.8,60,30),(20,60,95),(3.4,73,95),(12,86,95)): f=f.cut(C(*a))
f=f.fuse(C(382.4,300,530,.0,4.8).cut(C(380,300,530,-1,8)))
# 4) 옆 꺾음의 곧은 부분 y 13 까지 / 3) 위 끝 뒤로 10 mm 꺾음
f=f.fuse(B(0,.8,8.9,13,19,842)).fuse(B(599.2,600,8.9,13,19,842)).fuse(B(150,583,0,10.8,841.2,842))
# 1) 위 걸이 구멍 좌우 2개씩 (옆판 걸이 폭 10, 두께 1.2), 아래 M4 좌우 1개씩
for x in(12,588):
    for z in(713,770): f=f.cut(B(x-1.6,x+1.6,-1,3,z-7,z+7))
    f=f.cut(C(4.5,x,100))
Yc=lambda r:cq.Solid.makeCylinder(r,40,V(300,-20,530),V(0,1,0))
f=f.fuse(B(7.9,160,0,.8,640,693.5).cut(Yc(244)))
f=f.cut(B(18.0,147.8,-1,12,693.5,843).cut(Yc(244)))
fp=out('front_panel',f)
core=B(0,600,0,30,0,860).edges('|Z and <Y') if 0 else cq.Workplane().add(B(0,600,0,30,0,860)).edges('|Z and <Y').fillet(8).val()
wide=core.fuse(core.moved(cq.Location(V(-1.5,0,0)))).fuse(core.moved(cq.Location(V(1.5,0,0))))
for n in('control_skin','kick_flap'):
    s=i(f'd17h/{n}.step'); s=s.cut(wide.intersect(B(-5,40,-1,31,0,860))).cut(wide.intersect(B(560,605,-1,31,0,860)))
    if n=='control_skin':
        s=s.cut(B(100,610,-9,9,600,695))        # 6) 테이프 자리: 테두리 3 mm 만 앞판에 닿고 안쪽 1.0 mm 비움
        q=s.BoundingBox(); pk=B(q.xmin+3,560,-1,0,q.zmin+3,q.zmax-3).cut(C(2*(243),300,530)); tp=s.intersect(pk); s=s.cut(pk); out('skin_tape',tp)
    out(n,s)
import glob
P={os.path.basename(p)[:-5]:p for p in glob.glob('d17h/*.step') if os.path.getsize(p)>100}
for n in P:
    if n in('body','front_panel') : continue
    p=f'dh3/{n}.step' if os.path.exists(f'dh3/{n}.step') else P[n]
    try: v=fp.intersect(i(p)).Volume()
    except Exception as e: print(n,e); continue
    if v>.05: print('겹침',n,round(v,2))
