"""07:34 판: 드럼을 넣고 앞 칸막이를 달기 전에, 앞에서 Ø14 공구가 닿는 자리. 벨트 면 뒤 판 (y378) 까지.
   이어서 모터 커넥터를 위 (75~90도) 로 돌렸을 때 다른 부품과 거리"""
import cadquery as cq,os,sys
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={};H=(565.,90.)
for f in sorted(os.listdir(D)):
    n=f[:-5]
    if not f.endswith('.step') or 'idler' in n: continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>440 and q.xmin<598 and q.ymax>10 and q.ymin<480 and q.zmax>60 and q.zmin<330: S[n]=(s,q)
R=lambda s,t:s.rotate(V(H[0],0,H[1]),V(H[0],-1,H[1]),t)
def hits(c,skip=()):
    B=c.BoundingBox();return [n for n,(s,q) in S.items() if not any(k in n for k in skip) and not(q.xmin>B.xmax or q.xmax<B.xmin or q.ymin>B.ymax or q.ymax<B.ymin or q.zmin>B.zmax or q.zmax<B.zmin) and c.distance(s)<=0]
ok=('idler','front_','door','gasket','kick','plinth','ui_','latch','hinge','lint','roller','felt','defl')
print('앞 공구 길 (처음 y10)')
pts=[(474,284),(536,284),(505,284)]+[(x,z) for z in(200,215,230,245,260) for x in(545,557,569,581)]
for p in pts:
    c=cq.Solid.makeCylinder(7,367,V(p[0],10,p[1]),V(0,1,0));h=hits(c)
    print(p,'막음',[n for n in h if not any(k in n for k in ok)],'앞쪽 부품',[n for n in h if any(k in n for k in ok)],flush=True)
print('커넥터 상자 14x40x36 을 각도 a 로 (0 오른쪽, 90 위)')
for a in(60,75,90):
    b=cq.Workplane('XY').box(14,40,36).translate((56,440,0)).val().rotate(V(0,0,0),V(0,-1,0),a).translate(V(525,0,125))
    for t in(-9,0,19):
        c=R(b,t);r=sorted((round(c.distance(s),1),n) for n,(s,q) in S.items() if not n.startswith(('drum_motor','motor_')) and q.ymin<480 and q.ymax>400)[:3];print(a,t,r,flush=True)
