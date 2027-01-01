# 위에서 내려 끼우는 뒤집은 실패 + 벨트 막는 벽 한 몸 (PP). 코일 가운데 원점, z0 = 코일 맨 아래 가운데선
import cadquery as cq,math
H=34.0  # 코일 높이 (가운데선)
zt=H+1+1.0; top=zt+4.0
cap=cq.Workplane().circle(29.5).extrude(2.5).translate((0,0,top-2.5))
post=cq.Workplane().circle(20).circle(17.8).extrude(top-(-9)).translate((0,0,-9))
foot=cq.Workplane().circle(17.9).circle(2.3).extrude(2.5).translate((0,0,-9))
arc=(cq.Workplane().circle(29.5).circle(27.5).extrude(top+3).translate((0,0,-3)))
sec=cq.Workplane().polyline([(0,0),(80*math.cos(math.radians(50)),-80*math.sin(math.radians(50))),(120,0),(80*math.cos(math.radians(50)),80*math.sin(math.radians(50)))]).close().extrude(200).translate((0,0,-50))
s=cap.cut(cq.Workplane().circle(17.8).extrude(100)).union(post).union(foot).union(arc.intersect(sec))
for a in(60,180,300): # 끈 구멍: 갓과 기둥을 위아래로 지나는 홈
    s=s.cut(cq.Workplane().rect(14,4).extrude(200).translate((23,0,-50)).rotate((0,0,0),(0,0,1),a))
v=s.val();print(v.isValid(),len(v.Solids()),round(v.Volume()/1000*.905,1),'g');cq.exporters.export(s,'capillary_cap.step')
coil=cq.Workplane().circle(23).circle(21).extrude(H+2).translate((0,0,-1))
print('코일과 겹침',round(s.intersect(coil).val().Volume(),2),'틈',round(v.distance(coil.val()),2),'벽 맨 위가 관보다',top-(H+1))
w=s.rotate((0,0,0),(0,0,1),93).translate((515,320,266));cq.exporters.export(w,'capillary_cap_placed.step');W=w.val()
import glob,os
p='/mnt/project-files/dryer24/hp10/out/parts/';b=W.BoundingBox();print('자리',[round(x,1) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for f in glob.glob(p+'*.step'):
    n=os.path.basename(f)[:-5]
    if n.startswith('capillary') or n in('filter_drier','drum_lifters_x3'): continue
    q=cq.importers.importStep(f).val();c=q.BoundingBox()
    if c.xmin<b.xmax+12 and c.xmax>b.xmin-12 and c.ymin<b.ymax+20 and c.ymax>b.ymin-12 and c.zmin<b.zmax+20 and c.zmax>b.zmin-6:
        d=W.distance(q)
        if d<20: print(n,round(d,1),round(W.intersect(q).Volume(),1) if d==0 else '')
D=cq.importers.importStep(p+'drum_shell.step').val();sq=cq.importers.importStep(p+'pipe_suction.step').val()
print('흡입관~드럼 지금',round(D.distance(sq),2),'3 내린 뒤',round(D.distance(sq.translate(cq.Vector(0,0,-3))),2),'8 내리면',round(D.distance(sq.translate(cq.Vector(0,0,-8))),2))
