"""설명서 그림: 물통을 뺀 직후 윗면의 오목한 곳에 물이 고인 꼴 (넘침 표시). python tank_dish_pic.py → img_d2/tank_dish.png, step_tank/dish_ref.step (접시 꼴 참고)"""
import cadquery as cq,os,math
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepLib import BRepLib
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__));P=D+'/step_tank/'
# 접시: 물 구멍 (80,308) 둘레 r14 밖, x66 오른쪽, 42x56 둥근 네모에서 깊이 1.5, 비탈 30도 아래
box=lambda z0,z1,g:cq.Workplane().box(42-2*g,56-2*g,z1-z0).edges('|Z').fillet(14-g/2).translate((87,309,(z0+z1)/2))
dish=cq.Workplane('XY').workplane(offset=840.5).center(87,309).rect(36.4,50.4).workplane(offset=1.5).rect(42,56).loft().edges('not(#Z or |X or |Y)').fillet(8)
dish=dish.cut(cq.Workplane('XY').workplane(offset=840.3).center(80,308).circle(17).workplane(offset=1.8).circle(14).loft())
body=cq.importers.importStep(P+'tank_body.step')
cq.exporters.export(dish,P+'dish_ref.step')
V=sum(s.Volume() for s in dish.solids().vals());print('접시 부피 mL',round(V/1000,2))
b=body.cut(dish.union(cq.Workplane('XY').workplane(offset=842).center(87,309).rect(1,1).extrude(.1)))
E_=math.radians(38);A_=math.radians(32)
n=(-math.sin(A_)*math.cos(E_)*1,-math.cos(A_)*math.cos(E_),math.sin(E_)); xd=(math.cos(A_),-math.sin(A_),0)
yd=(n[1]*xd[2]-n[2]*xd[1],n[2]*xd[0]-n[0]*xd[2],n[0]*xd[1]-n[1]*xd[0])
pr=lambda p:(sum(a*c for a,c in zip(p,xd)),sum(a*c for a,c in zip(p,yd)))
h=HLRBRep_Algo()
for w in(b,*[cq.importers.importStep(P+q+'.step') for q in('tank_front','tank_lid','tank_inlet_valve','tank_inlet_cage','tank_float_insert','tank_float_disc')]):
    for s in w.solids().vals(): h.Add(s.wrapped)
h.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*n),gp_Dir(*xd))));h.Update();h.Hide();r=HLRBRep_HLRToShape(h)
L=[]
for f,w in((r.VCompound,5),(r.OutLineVCompound,7),(r.Rg1LineVCompound,1.6)):
    c=f()
    if c is None or c.IsNull(): continue
    BRepLib.BuildCurves3d_s(c)
    for e in cq.Shape.cast(c).Edges():
        q=[e.positionAt(t/16) for t in range(17)];L.append((w,[(v.x,v.y) for v in q]))
X=[p[0] for _,q in L for p in q];Y=[p[1] for _,q in L for p in q];O=pr((87,309,842))
def ring(rx,ry,x0,y0,r,z):
    o=[]
    for cx,cy,a in((rx-r,ry-r,0),(-rx+r,ry-r,90),(-rx+r,-ry+r,180),(rx-r,-ry+r,270)): o+=[pr((x0+cx+r*math.cos(math.radians(a+t)),y0+cy+r*math.sin(math.radians(a+t)),z)) for t in range(0,91,6)]
    return o
def draw(w,h,ox,oy,S,k):      # (ox,oy) 이 그림 가운데. 2배로 그려 줄임
    im=Image.new('RGB',(w*2,h*2),'#FFFFFF');d=ImageDraw.Draw(im);m=lambda p:((p[0]-ox)*S*2+w,h-(p[1]-oy)*S*2)
    d.polygon([m(p) for p in ring(20.4,27.4,87,309,8,841.8)],fill='#8CC3EA')
    d.polygon([m(pr((80+15*math.cos(t/20*math.pi),308+15*math.sin(t/20*math.pi),842))) for t in range(40)],fill='#FFFFFF')
    for g,q in L: d.line([m(p) for p in q],fill='#1D1E20' if g>2 else '#b5b1a9',width=max(2,round(g*k)),joint='curve')
    return im.resize((w,h),Image.LANCZOS)
S=2.6;W,H=int((max(X)-min(X))*S+560),int((max(Y)-min(Y))*S+80);cx,cy=(max(X)+min(X))/2+230/S,(max(Y)+min(Y))/2
im=draw(W,H,cx,cy,S,.8);d=ImageDraw.Draw(im);c=((O[0]-cx)*S+W/2,H/2-(O[1]-cy)*S);R=108
d.ellipse([c[0]-R,c[1]-R,c[0]+R,c[1]+R],outline='#E8742A',width=6)
w=h=560;x0,y0=W-w-24,24;im.paste(draw(w,h,O[0]-3,O[1],8.6,1.1),(x0,y0));d.rounded_rectangle([x0,y0,x0+w,y0+h],18,outline='#E8742A',width=6);d.line([(c[0]+R,c[1]),(x0,c[1] if y0<c[1]<y0+h else y0+h/2)],fill='#E8742A',width=6)
im.save(D+'/img_d2/tank_dish.png');print(im.size)
