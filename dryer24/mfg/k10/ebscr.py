import trimesh,json,numpy as np
from trimesh.collision import CollisionManager
for d in('hp11','h10'):
    R=f'/tmp/{d}/hp2/out/';F=json.load(open(R+'fasteners.json'))
    for extra in(['ebox'],['ebox','main_pcb','pcb_standoffs','ipm_heatsink','ipm_fan_duct','ipm_fan','pcb_components','controller_pcb']):
        m=CollisionManager()
        import os
        for n in extra:
            if os.path.exists(R+f'parts/{n}.stl'):m.add_object(n,trimesh.load(R+f'parts/{n}.stl'))
        for f in F:
            if f['name'].startswith('scr_ebox_'):
                p=np.array(f['p'],float);s=p+[0,0,4.2];o=[]
                for r in(3.5,5,6):
                    c=trimesh.creation.cylinder(radius=r,segment=[s,s+[0,0,350]],sections=24);o.append(sorted(m.in_collision_single(c,return_names=True)[1]))
                print(d,len(extra),f['name'],o)
    for n in('ebox','main_pcb','pcb_standoffs','pcb_components'):
        if os.path.exists(R+f'parts/{n}.stl'):
            q=trimesh.load(R+f'parts/{n}.stl');print(d,n,q.bounds.round(1).tolist(), [c.bounds.round(1).tolist() for c in q.split()][:8] if 'stand' in n else '')
