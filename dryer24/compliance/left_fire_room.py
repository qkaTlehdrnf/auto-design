# 왼벽에 센서 머리 (Ø7, 벽 안 17.5, 벽 밖 몸통 20) 자리가 비는가: 부품마다 가장 가까운 거리
import trimesh,sys,glob,os,numpy as np
D=sys.argv[1]; L=sorted(glob.glob(D+'/*.stl'))
M={os.path.basename(p)[:-4]:trimesh.load(p,force='mesh') for p in L}
H=M['lint_housing'];print('필터 집',H.bounds.round(1).tolist())
for z in (253,257,261):
  for y in (65,70,75,80,85):
    l,_,_=H.ray.intersects_location([(H.bounds[0][0]-5,y,z)],[(1,0,0)]);print(z,y,'왼벽 만나는 x',sorted(l[:,0].round(1))[:5])
l,_,_=H.ray.intersects_location([(H.bounds[0][0]-5,75,257)],[(1,0,0)]);x=sorted(l[:,0])
w0,w1=x[0],x[1]
def box(a,b): return np.array([[a,75-4,253],[b,75+4,261]])
def near(a,b,skip=()):
  s=trimesh.creation.cylinder(3.5,b-a,sections=16).apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])).apply_translation([(a+b)/2,75,257]); pts=np.vstack([trimesh.sample.sample_surface(s,300,seed=1)[0],[[t,75,257] for t in np.linspace(a,b,30)]])
  o=[]
  for n,m in M.items():
    if n in skip or (m.bounds[0]-20>box(a,b)[1]).any() or (m.bounds[1]+20<box(a,b)[0]).any(): continue
    d=trimesh.proximity.closest_point(m,pts)[1]; o.append((round(float(d.min()),1),n))
  return sorted(o)[:7]
print('벽',w0,w1);print('안쪽 17.5:',near(w1+1,w1+17.5));print('바깥 20:',near(w0-20,w0-1))
