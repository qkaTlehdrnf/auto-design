import trimesh,json,numpy as np
from trimesh.collision import CollisionManager
R='/tmp/h10/hp2/out/';O=R+'parts/';P=json.load(open(R+'parts.json'));F=json.load(open(R+'fasteners.json'))
ld=lambda n:trimesh.load(O+n+'.stl')
MOD=[n for n in P if P[n]['step'] in(1.7,1.8,2,3,4,4.5,5,10)]
EB=[n for n in P if P[n]['step'] in(11.5,11.6)];print(EB)
i=trimesh.boolean.intersection([ld('hp_module_lower').apply_translation([0,0,2]),ld('ebox')]);print('모듈 +2 에서 겹침',round(i.volume),i.bounds.round(1).tolist())
i=trimesh.boolean.intersection([ld('hp_module_lower').apply_translation([0,0,60]),ld('ebox')]);print('모듈 +60 겹침',round(i.volume),i.bounds.round(1).tolist())
st=CollisionManager()
for n in P:
    if P[n]['step']<=11 and n not in('evaporator','condenser') : st.add_object(n,ld(n))
print('step<=11',sorted({P[n]['step'] for n in P if P[n]['step']<=11}))
def sw(vec,ds):
    h={}
    for d in ds:
        T=np.eye(4);T[:3,3]=np.array(vec)*d
        for n in EB:
            _,ns=st.in_collision_single(ld(n),T,return_names=True)
            for q in ns:h.setdefault((n,q),[]).append(d)
    return {k:(v[0],v[-1]) for k,v in h.items()}
ds=[0,1,2,4,8,15,25,40,60,90,120,180,250]
print('전기함 위에서',sw([0,0,1],ds));print('전기함 왼쪽에서',sw([-1,0,0],ds))
for n in EB:st.add_object(n,ld(n))
for f in F:
    if f['name'].startswith(('scr_ebox','scr_mod_141','scr_drv','scr_cradle')):
        a=np.array(f['p'],float);u=-np.array(f['axis'],float); s=a+u*4.2;r=[]
        for rad in(3.5,5,6):
            h,ns=st.in_collision_single(trimesh.creation.cylinder(radius=rad,segment=[s,s+u*350],sections=20),return_names=True);r.append((2*rad,sorted(ns)))
        print(f['name'],f['p'],f['axis'],f['spec'][:40],r)
b=ld('base_pan')
for x,y in((60,310),(60,320),(60,330),(60,340),(50,350)):
    print((x,y),[sorted(set(np.round(b.ray.intersects_location([[x+dx,y+dy,60]],[[0,0,-1]])[0][:,2],1))) for dx,dy in((0,0),(6,0),(-6,0),(0,6),(0,-6))], [n for n in P if n!='base_pan' and (lambda B:B[0][0]<x+8 and B[1][0]>x-8 and B[0][1]<y+8 and B[1][1]>y-8 and B[0][2]<34)(ld(n).bounds)])
