import trimesh,numpy as np
L=lambda n: trimesh.load(f'd11/{n}.stl',force='mesh'); CM=trimesh.collision.CollisionManager
import glob,os
T=lambda x=0,y=0,z=0: trimesh.transformations.translation_matrix([x,y,z]); R=lambda a: trimesh.transformations.rotation_matrix(np.radians(a),[0,0,1],[525,-22,0])
D=['door_ring','door_trim','door_lens','door_bowl','door_gasket','hinge_door','latch_hook','hinge_barrel_1','hinge_barrel_2']
F=['body','control_skin','band_control','kick_flap','finger_guard','hinge_fixed','blank_cover','drawer','band_drawer','knob']
pin=trimesh.creation.cylinder(3.45,109.8); pin.apply_translation([525,-22,530]); al=CM(); [al.add_object(n,L(n)) for n in D+F]
for s in (-1,1):
    h=set()
    for t in range(2,260,3): h|={(n,) for n in al.in_collision_single(pin,T(z=s*t),return_names=True)[1]}
    print('핀',s,h)
d,f=CM(),CM(); [d.add_object(n,L(n)) for n in D]; [f.add_object(n,L(n)) for n in F+['hinge_washer_1','hinge_washer_2']]
for a in (2,10,20,30,40,50):
    ok=[]
    for dx,dy in ((0,-1),(-.3,-1),(.3,-1),(.6,-1),(-.6,-1)):
        h=set()
        for t in (0.6,1.5,3,5,8,12,18,25,35,50,80):
            for n in D: d.set_transform(n,T(dx*t,dy*t)@R(a))
            h|=set(f.in_collision_other(d,return_names=True)[1])
        ok.append(((dx,dy),len(h),sorted(h)[:2]))
    print('문',a,ok)
# M5 공구 길 Ø8 (문·원통·핀 뗀 뒤)
f=CM(); [f.add_object(n,L(n)) for n in F]
for x,z in ((523,454),(528,485),(528,575),(523,606)):
    c=trimesh.creation.cylinder(4,80); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); c.apply_translation([x,-44,z]); print('비트',x,z,f.in_collision_single(c,return_names=True))
