import sys,glob,os,trimesh,numpy as np
from scipy.spatial import cKDTree as K
S=sys.argv[1];M={os.path.basename(f)[:-4]:trimesh.load(f,force='mesh') for f in glob.glob(S+'/stl/*.stl')}
DOOR=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge_door','hinge_barrel','hinge_pin','pin_plug','plug_lock','hinge_glass','ring_sleeve','glass_','earth_tab','bowl_pad','hinge_bush','hinge_contact','door_hook','scr_trim','scr_bowl','bowl_sleeve')
rng=np.random.default_rng(1)
def pts(m):
  n=int(min(600000,m.area/0.12));p=m.sample(n,seed=1);r=np.hypot(p[:,0]-525.,p[:,1]+22);return p[(r<112)&(abs(p[:,2]-440)<126)&(p[:,1]>-45)]
P={n:pts(m) for n,m in M.items()};F=[n for n in P if not n.startswith(DOOR) and len(P[n])];D=[n for n in P if n.startswith(DOOR) and len(P[n])]
fx=np.vstack([P[n] for n in F]);fi=np.concatenate([np.full(len(P[n]),i) for i,n in enumerate(F)]);T=K(fx)
dx=np.vstack([P[n] for n in D]);di=np.concatenate([np.full(len(P[n]),i) for i,n in enumerate(D)])
d,j=T.query(dx);r=np.hypot(dx[:,0]-525.,dx[:,1]+22)
for a,b in((30,40),(40,45),(45,50),(50,55),(55,60),(60,70),(70,80),(80,100)):
  s=np.where((r>=a)&(r<b))[0]
  o={}
  for i in s[np.argsort(d[s])]:
    k=(D[di[i]],F[fi[j[i]]])
    if k not in o: o[k]=(round(d[i],1),dx[i].round(0).astype(int).tolist())
    if len(o)>=5:break
  print(S[-4:],a,b,o)
