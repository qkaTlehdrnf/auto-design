# 6f 플로트 통 돌림 멈춤 턱: 세로로 층을 세고 (코어는 아래로 빠짐) 옆 틈 (금형 날 폭) 을 잰다
import cadquery as cq,numpy as np,math,sys
from shapely.geometry import Point,box
sys.path.insert(0,'/tmp')
R='/mnt/project-files/dryer24/design/step_tank/'
CX,CY=42,308
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
def loc(f):
    s=cq.importers.importStep(f).intersect(cq.Workplane('XY').box(60,60,40,centered=(True,True,False)).translate((CX,CY,805))); return s
B={k:loc(R+p) for k,p in(('6e','tank_body.step'),('6f','cand_6f/tank_body.step'))}
C={k:BRepClass3d_SolidClassifier(v.val().wrapped if len(v.vals())==1 else v.combine().val().wrapped) for k,v in B.items()}
def inn(k,x,y,z): C[k].Perform(gp_Pnt(x,y,z),1e-4); return C[k].State()==TopAbs_IN
print('턱 부피',round(B['6f'].cut(B['6e']).val().Volume(),1),'없어진 것',round(sum(s.Volume() for s in B['6e'].cut(B['6f']).solids().vals()),1))
zs=np.arange(806.1,842.3,.3)
def runs(k,r,a):
    x=CX+r*math.cos(math.radians(a)); y=CY+r*math.sin(math.radians(a)); m=[inn(k,x,y,z) for z in zs]; o=[];st=None
    for z,q in zip(zs,m):
        if q and st is None: st=z
        if not q and st is not None: o.append((round(st,1),round(z,1))); st=None
    if st is not None: o.append((round(st,1),842.))
    return o
for a in(-60,-40,-30,-27,-24,-20,-16,-12,-8,0,20,45):
    print(a,{r:runs('6f',r,a) for r in(15,16,16.6,17.5,19,21,24)})
print('--- z 별 둘레 (r 17.5) 재료 각도');
for z in(832,834,835.5,836.8,838,839.5,841):
    row=''.join('#' if inn('6f',CX+17.5*math.cos(math.radians(a)),CY+17.5*math.sin(math.radians(a)),z) else '.' for a in range(-180,180,5)); print(z,row)
