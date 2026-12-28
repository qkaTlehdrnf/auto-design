import cadquery as cq,math
from cadquery import importers as I
N=['door_lens','door_trim','door_ring','door_bowl','door_seal_soft','door_gasket','hinge_door','hinge_barrel_1','hinge_barrel_2','latch_hook','latch_plug','door_magnet']
S={n:cq.Compound.makeCompound(I.importStep(n+'.step').solids().vals()) for n in N}
cy=lambda x,z,r,y0,y1: cq.Solid.makeCylinder(r,y1-y0,cq.Vector(x,y0,z),cq.Vector(0,1,0))
def v(a,b):
    try: return round(a.intersect(b).Volume(),1)
    except Exception as e: return str(e)[:20]
for a in(45,75,105,135,225,255,285,315):
    x,z=300+230.2*math.cos(math.radians(a)),530+230.2*math.sin(math.radians(a)); r={}
    for D in(5.6,8,10,12):
        t=cy(x,z,D/2,-21.55,60); r[D]={n:v(t,S[n]) for n in N if v(t,S[n])not in(0,0.0)}
    head=cy(x,z,2.8,-22.1,-21.7).intersect(S['door_ring']).Volume()/(math.pi*2.8**2*.4)
    print(a,(round(x,1),round(z,1)),'공구',r,'머리 자리 닿는 비율 %.2f'%head)
f=lambda a,b:round(S[a].distance(S[b]),2)
print('유리-테',f('door_lens','door_trim'),'유리-고리',f('door_lens','door_ring'),'유리-경첩판',f('door_lens','hinge_door'),'유리-원통',f('door_lens','hinge_barrel_1'))
