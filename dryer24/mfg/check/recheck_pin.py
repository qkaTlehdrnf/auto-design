import trimesh,json,numpy as np,math
from trimesh.collision import CollisionManager
O='/tmp/hp3/hp2/out/parts/';P=json.load(open('/tmp/hp3/hp2/out/parts.json'))
cyl=lambda a,b,r:trimesh.creation.cylinder(radius=r,segment=[a,b],sections=24)
c=CollisionManager()
for n,p in P.items():
    if p['step']<=18 and n not in('evaporator','condenser','idler_arm','idler_pulley','idler_stop_pin'): c.add_object(n,trimesh.load(O+n+'.stl'))
db=trimesh.load(O+'drive_bracket.stl'); print('bracket y',db.bounds[:,1])
for a,b,r in((374,400,2.9),(384,520,6),(384,640,6),(384,640,4),(384,700,3)):
    h,n=c.in_collision_single(cyl((518.5,a,245),(518.5,b,245),r),return_names=True); print('핀 통로',a,b,2*r,sorted(n))
# 팔의 핀 구멍이 받침판 구멍과 맞는 각
u=np.array([-40,69.3]);u=u/np.hypot(*u); p=u*40
for t in(-11,-11.5,-12): A=math.radians(t); print(t,round(545+p[0]*math.cos(A)+p[1]*math.sin(A),2),round(215-p[0]*math.sin(A)+p[1]*math.cos(A),2))
mod=CollisionManager()
for n,p in P.items():
    if (p['step']<=1.4 or p['step'] in(1.7,1.8,2,3,4,4.5,5,10)) and n not in('evaporator','condenser'): mod.add_object(n,trimesh.load(O+n+'.stl'))
bp=trimesh.load(O+'base_pan.stl')
for x,y,z in((490,184,27.5),(590,46,27.5),(590,178,27.5),(462,44,27.5),(579,630,27.5)):
    out=[]
    for r in(3.5,5,6):
        for L in(25,70,150,400):
            h,nm=mod.in_collision_single(cyl((x,y,z),(x,y,z+L),r),return_names=True)
            if h: out.append((2*r,L,sorted(nm))); break
        else: out.append((2*r,'ok'))
    print((x,y),out)
print('---')
for r in(4,6,9): print('핀 뒤쪽 통로 Ø',2*r,sorted(c.in_collision_single(cyl((518.5,386,245),(518.5,680,245),r),return_names=True)[1]))
pal=trimesh.load(O+'hp_pallet.stl')
def solid(m,x,y,w=5): return all(len(m.ray.intersects_location([[x+a,y+b,60]],[[0,0,-1]])[0])>0 for a,b in((0,0),(w,0),(-w,0),(0,w),(0,-w)))
for L in range(150,400,10):
    if mod.in_collision_single(cyl((590,178,27.5),(590,178,27.5+L),6)): print('590,178 막히는 높이 z',27.5+L); break
print('Ø12 가능',[(x,y) for y in range(150,206,4) for x in range(550,592,3) if solid(pal,x,y) and not mod.in_collision_single(cyl((x,y,27.5),(x,y,430),6))])
print('Ø10 가능',[(x,y) for y in range(150,206,4) for x in range(550,592,3) if solid(pal,x,y) and not mod.in_collision_single(cyl((x,y,27.5),(x,y,430),5))])
