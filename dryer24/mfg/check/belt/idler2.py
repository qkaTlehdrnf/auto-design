"""둘째 아이들러 (오른 줄 바깥) 자리: 벨트 길이, 감김, 둘레와의 거리"""
import cadquery as cq,sys,math,os
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/';sys.path.insert(0,H)
from beltpath import loop
C=(300,538);R=280.15;M=(525,125);r=12.15
L=lambda n:cq.importers.importStep(D+n+'.step').val()
names=[f[:-5] for f in os.listdir(D) if f.endswith('.step')];box=cq.Workplane().box(110,24,230).translate((555,370,215)).val().BoundingBox();near={}
for n in names:
    if any(k in n for k in('belt','idler','drum_motor_pulley','bracket')) and n!='roller_bracket_2': continue
    try: s=L(n);b=s.BoundingBox()
    except Exception: continue
    if b.xmin<box.xmax and b.xmax>box.xmin and b.ymin<box.ymax and b.ymax>box.ymin and b.zmin<box.zmax and b.zmax>box.zmin: near[n]=s
print(list(near))
for d in(50,40,30):
  for x in(540,545,550,555,560,565):
    for z in(170,200,230,260):
        try: p,Ln,w=loop([(C,R),((505,284.3),-27.15),(M,r),((x,z),-(d/2+2.15))])
        except ValueError: continue
        if math.dist((x,z),M)<d/2+2.15+r+3 or math.dist((x,z),(505,284.3))<d/2+25+9 or math.dist((x,z),C)<R+2+d/2+5 or w[2]>240 or w[3]>120 or w[3]<8 or w[2]<150: continue
        c=cq.Solid.makeCylinder(d/2,11,cq.Vector(x,364.5,z),cq.Vector(0,1,0));q=sorted((round(c.distance(s),1),n) for n,s in near.items())[:2]
        print(f'Ø{d} ({x},{z}) 길이 {Ln:.0f} 감김 모터 {w[2]:.0f} 둘째 {w[3]:.0f}',q,flush=True)
