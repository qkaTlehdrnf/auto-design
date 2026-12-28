import trimesh,glob,os
from trimesh.collision import CollisionManager as CM
P='/mnt/project-files/dryer24/hp10/out/parts/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in sorted(glob.glob(P+'*.stl'))}; cm=CM()
for k,m in M.items(): cm.add_object(k,m)
def T(n,*b):
    x0,x1,y0,y1,z0,z1=b; q=trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]]); _,s=cm.in_collision_single(q,return_names=True); print(n,b,sorted(k for k in s if not k.startswith('hose')) or '빔')
T('뒤로',100,150,381,420,23,80); T('뒤로 더',100,150,381,460,23,80); T('뒤로 100',100,150,381,480,23,80)
T('앞으로',100,150,250,299,23,80); T('앞 더',100,150,220,299,23,80)
T('왼쪽',60,99,300,380,23,80); T('왼쪽 70',72,99,300,380,23,80); T('왼쪽 넓게',60,99,220,420,23,80)
b=M['base_pan'].bounds if 'base_pan' in M else None; print(b)
print('---')
T('왼뒤',66,99,306,480,23,80); T('왼뒤',66,99,306,520,23,80); T('뒤 x99~146',99,146,381,480,24,80); T('뒤 x99~146',99,146,381,520,24,80)
