# 디자인 tank.py 를 읽어 세 곳만 바꾼 시험 모양 (제안 확인용)
t=open('/tmp/t4/tank.py').read()
def R(a,b,n=1):
    global t; assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
R("bead(20.5,y,706,790,BD)","bead(20.5,y,660,787,BD)"); R("bead(20.5+S,y,706,790,BD)","bead(20.5+S,y,660,787,BD)")   # 골을 바닥까지
R("((62,722),(102,760))","((62,690),(102,690))"); R("extrude(794-z0)","extrude(787-z0)")
R("inn=inn.cut(inn.intersect(B(0,200,0,600,794.5,801.5)).cut(core))","""
mo=lambda x,y: out.moved(cq.Location(V(x,y,0)))
band=out.fuse(mo(-1,0)).fuse(mo(1,0)).fuse(mo(0,1)).intersect(B(0,200,0,600,788.5,795.5)); out=out.fuse(band)""")           # 띠를 바깥으로, 이음 z 792
R(",ZB+1,792)",",ZB+1,787)")
t=t.split("# 위에서 끼우는 부품 하나")[0]
open('/tmp/v5/v5.py','w').write(t+"\nq=t.BoundingBox();print(t.isValid(),len(t.Solids()),round(t.Volume()/1e3),q.xmin,q.xmax,q.ymax)\ncq.exporters.export(cq.Workplane().add(t),'/tmp/v5/body.step')\nw=inn.cut(t).intersect(B(0,200,0,600,600,LV));print('물(플로트 통 빼기 전)',round(max(s.Volume() for s in w.Solids())/1e6,3))\n")
