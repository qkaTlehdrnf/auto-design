import trimesh,glob,os,numpy as np
D='/mnt/project-files/dryer24/hp10/out/parts/'; m=trimesh.collision.CollisionManager()
for p in glob.glob(D+'*.stl'):
    n=os.path.basename(p)[:-4]
    if n in('rear_panel','rear_panel_stiffener','top_panel','front_panel','side_panel_L') or n.startswith('FAST__scr_rp') or n.startswith('FAST__scr_stf'): continue
    m.add_object(n,trimesh.load(p,force='mesh'))
for x,y in ((40,620),(40,600),(40,580),(75,325),(30,60),(30,40)):
    for z0,h in ((26,60),(26,120),(26,300)):
        c,k=m.in_collision_single(trimesh.creation.cylinder(7,segment=[[x,y,z0],[x,y,z0+h]]),return_names=True); print((x,y),'위로',h,sorted(k)[:5] if c else '빔')
    c,k=m.in_collision_single(trimesh.creation.cylinder(18,segment=[[x,y,40],[x,y+200 if y>300 else y-200,40]]),return_names=True); print('   뒤/앞에서 손 Ø36',sorted(k)[:6] if c else '빔')
