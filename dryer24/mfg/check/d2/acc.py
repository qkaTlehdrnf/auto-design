"""D2 조립성: 경첩 핀 길, 본체 구조, 부품 질량, 덧판 뒤 고정 요소, 틈"""
import cadquery as cq,glob,os,trimesh,numpy as np
P={os.path.basename(f)[:-5]:cq.importers.importStep(f).combine().val() if 0 else cq.importers.importStep(f).val() for f in glob.glob('step_d2/*.step')}
for f in list(P):
    w=cq.importers.importStep(f'step_d2/{f}.step'); P[f]=cq.Compound.makeCompound(w.vals()) if len(w.vals())>1 else w.val()
rho=dict(door_lens=2.5,door_ring=1.05,door_trim=1.05,door_bowl=.95,door_gasket=1.1,hinge_door=7.9,body=7.85)
for n,s in sorted(P.items()):
    b=s.BoundingBox();print(f'{n:15s} solids {len(s.Solids())} {s.Volume()/1e3:7.1f} cm3 x{b.xmin:.1f}~{b.xmax:.1f} y{b.ymin:.1f}~{b.ymax:.1f} z{b.zmin:.1f}~{b.zmax:.1f}',f'{s.Volume()/1e6*rho[n]:.2f} kg' if n in rho else '')
ax=lambda r,z0,z1:cq.Solid.makeCylinder(r,z1-z0,cq.Vector(525,-22,z0),cq.Vector(0,0,1))
door=['door_lens','door_trim','door_ring','door_bowl','door_gasket']
for r in(2,2.5,3,4):
  for nm,z0,z1 in(('위에서',585.2,850),('아래에서',220,474.8)):
    c=ax(r,z0,z1);h=[]
    for n in door+['body','control_skin','kick_flap','hinge_fixed','drawer']:
        i=c.intersect(P[n])
        if i.Volume()>.5: b=i.BoundingBox();h.append((n,round(i.Volume()),round(b.zmin),round(b.zmax)))
    print('핀 길 반지름',r,nm,h)
print('팔 대 본체',round(P['hinge_fixed'].intersect(P['body']).Volume(),1)); b=P['hinge_fixed'].BoundingBox()
x0=P['body'].intersect(cq.Solid.makeBox(4,10,60,cq.Vector(509,-5,500)));print('팔 자리 앞판 구멍? 남은 판 부피',x0.Volume())
# 본체는 몇 장인가: 앞/옆/위/바닥 존재
for nm,bx in dict(앞=((250,-4,700),(20,6,20)),왼쪽=((-1,300,400),(3,20,20)),위=((300,300,848),(20,20,4)),바닥=((300,300,19),(20,20,4)),뒤=((300,636,400),(20,6,20))).items():
    print('본체',nm,round(P['body'].intersect(cq.Solid.makeBox(*bx[1],cq.Vector(*bx[0]))).Volume(),1))
from itertools import combinations
mv={n:P[n] for n in P if n!='body'}
for a,b in combinations(P,2):
    A,B=P[a].BoundingBox(),P[b].BoundingBox()
    if A.xmin<B.xmax+3 and B.xmin<A.xmax+3 and A.ymin<B.ymax+3 and B.ymin<A.ymax+3 and A.zmin<B.zmax+3 and B.zmin<A.zmax+3:
        v=P[a].intersect(P[b]).Volume(); d=P[a].distance(P[b]); print(a,b,'겹침' if v>.5 else '틈',round(v,1) if v>.5 else round(d,2))
