import trimesh,json,numpy as np,math
from trimesh.collision import CollisionManager
R='/tmp/hp4/hp2/out/';O=R+'parts/';P=json.load(open(R+'parts.json'));F=json.load(open(R+'fasteners.json'));F=F if isinstance(F,list) else list(F.values())
print(len(P),len(F)); ld=lambda n:trimesh.load(O+n+'.stl')
cyl=lambda a,b,r:trimesh.creation.cylinder(radius=r,segment=[a,b],sections=24)
mod=CollisionManager()
for n,p in P.items():
    if (p['step']<=1.4 or p['step'] in(1.7,1.8,2,3,4,4.5,5,10)) and n not in('evaporator','condenser'): mod.add_object(n,ld(n))
H=lambda f:f.get('head_h',3.5)
for f in F:
    if not any(k in f['name'] for k in('scr_pal','scr_mod_')): continue
    x,y,z=f['p']; z+=4.2; out=[]
    for r in(3.5,4,5,6):
        for L in(25,70,150,400):
            h,nm=mod.in_collision_single(cyl((x,y,z),(x,y,z+L),r),return_names=True)
            if h: out.append((2*r,L,sorted(nm))); break
        else: out.append((2*r,'ok'))
    print(f['name'],f['p'],f['thread_into'],f['clamps'],out)
def ray(n,o,d):
    m=ld(n); l,_,_=m.ray.intersects_location([o],[d]); return sorted(np.round(np.array(l).reshape(-1,3)@np.abs(np.array(d)),1).tolist())
for x,y in((60,290),(560,440)): print('위치 구멍',(x,y),ray('base_pan',(x,y,60),(0,0,-1)),[len(ray('base_pan',(x+a,y+b,60),(0,0,-1))) for a,b in((4.8,0),(-4.8,0),(0,4.8),(0,-4.8))])
for y in(90,420): print('귀 y',y,ray('hp_module_lower',(141-15,y,400),(0,0,-1)))
print('하우징',ld('hp_module_lower').bounds.round(1).tolist(),'받침판',ld('hp_pallet').bounds.round(1).tolist())
print('스터드',[n for n in P if 'stud' in n],[f['name'] for f in F if 'stud' in f['name']])
print('등뼈 구멍',ray('hp_pallet',(700,240,60),(-1,0,0)),ray('hp_pallet',(700,250,60),(-1,0,0)))
for n in('front_bulkhead','rear_bulkhead','roller_bracket_1','roller_bracket_2','side_panel_L','side_panel_R'): print(n,ld(n).bounds[:,0].round(2))
for n in('drum_hub','front_felt_seal'): print(n,P[n].get('note'),P[n]['process'][:300])
