import trimesh,numpy as np,glob,os,math
from trimesh.collision import CollisionManager as CM
D={os.path.basename(f)[:-4]:trimesh.load(f,force='mesh') for f in glob.glob('step_d2/*.stl')}
def cyl(r,a,b):
    return trimesh.creation.cylinder(radius=r,segment=[a,b],sections=48)
def hit(m,names):
    c=CM(); [c.add_object(n,D[n]) for n in names if n in D]
    return sorted(c.in_collision_single(m,return_names=True)[1])
for n in('hinge_fixed','hinge_door','hinge_barrel_1','hinge_barrel_2','door_seal_soft','finger_guard','guard_cap_1','guard_cap_2','guard_cap_3','guard_cap_4','pin_plug','hinge_pin','door_ring','door_bowl','door_gasket','door_trim','door_lens'):
    print(n,D[n].bounds.round(1).tolist(),round(D[n].volume/1e3,1),len(D[n].split(only_watertight=False)))
door=['door_ring','door_bowl','door_gasket','door_trim','door_lens','door_seal_soft','hinge_barrel_1','hinge_barrel_2']
CZ=530
SCR=[(300+math.sqrt(212**2-d*d),CZ+d) for d in(-160,-143,143,160)]
def dist(a,b):
    c=CM(); c.add_object('b',D[b]); return round(c.min_distance_single(D[a]),2)
def contact(a,b,t=.15):
    p,f=trimesh.sample.sample_surface(D[a],3000,seed=1); d=abs(PQ(D[b]).signed_distance(p)) if 0 else np.concatenate([trimesh.proximity.closest_point(D[b],q)[1] for q in np.array_split(p,60)])
    k=d<t; q=p[k]; return round(k.mean()*D[a].area),(q.min(0).round(1).tolist(),q.max(0).round(1).tolist()) if k.any() else None
def dist(a,b):
    c=CM(); c.add_object('b',D[b]); return round(c.min_distance_single(D[a]),2)
print('원통 접촉');
for b in('hinge_door','door_ring','door_trim','door_lens','hinge_fixed','hinge_pin','finger_guard'): print(' ',b,dist('hinge_barrel_1',b))
# 원통 빼는 방향 (판에서)
c=CM(); [c.add_object(n,D[n]) for n in('hinge_door',)]
for nm,v in dict(px=(1,0,0),nx=(-1,0,0),py=(0,1,0),ny=(0,-1,0),pz=(0,0,1),nz=(0,0,-1)).items():
    bad=[s for s in(.3,.6,1,2,4,7,12,20,40,80) if c.in_collision_single(D['hinge_barrel_1'],np.r_[np.c_[np.eye(3),np.array(v)*s],[[0,0,0,1]]])]
    print('  원통 1',nm,'걸리는 이동',bad)
sec=D['hinge_barrel_1'].section(plane_origin=(0,0,470),plane_normal=(0,0,1)); print('원통 단면 고리 수',len(sec.discrete),[ (l[:,:2].min(0).round(1).tolist(),l[:,:2].max(0).round(1).tolist()) for l in sec.discrete])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,3,figsize=(24,15)); col=dict(hinge_fixed='r',hinge_door='b',hinge_barrel_1='c',hinge_barrel_2='c',door_seal_soft='g',finger_guard='orange',door_ring='k',door_trim='gray',door_lens='skyblue',door_bowl='m',door_gasket='lime',body='brown',hinge_pin='pink',guard_cap_1='y',pin_plug='y')
for a,z in zip(ax.flat,(425,452,472,490,530,650)):
    for n,cc in col.items():
        s=D[n].section(plane_origin=(0,0,z+.01),plane_normal=(0,0,1))
        if s is not None:
            for l in s.discrete: a.plot(l[:,0],l[:,1],c=cc,lw=1.5,label=n)
    a.set_xlim(460,562); a.set_ylim(-42,12); a.set_aspect('equal'); a.set_title(f'z {z}')
    h,l=a.get_legend_handles_labels(); u=dict(zip(l,h)); a.legend(u.values(),u.keys(),fontsize=8)
plt.tight_layout(); plt.savefig('sec.png',dpi=70)
