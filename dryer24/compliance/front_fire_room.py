# 앞벽에 화재 NTC 머리 (Ø7, y 방향) 자리: 부품마다 가장 가까운 거리. 인자: STL 폴더, x
import trimesh,sys,glob,os,numpy as np
D=sys.argv[1];X=float(sys.argv[2]);Zc=258.
M={os.path.basename(p)[:-4]:trimesh.load(p,force='mesh') for p in glob.glob(D+'/*.stl')};H=M['lint_housing']
l,_,_=H.ray.intersects_location([(X,H.bounds[0][1]-5,Zc)],[(0,1,0)]);y=sorted(l[:,1].round(2));print('벽 y',y)
w0,w1=y[0],y[1]
def near(a,b,r,f=None):
  t=np.linspace(0,2*np.pi,25)[:-1];P=np.array([[X+r*np.cos(q),yy,Zc+r*np.sin(q)] for yy in np.linspace(a,b,25) for q in t]+[[X,yy,Zc] for yy in np.linspace(a,b,25)]);o=[]
  for n,m in M.items():
    if (m.bounds[0]-25>P.max(0)).any() or (m.bounds[1]+25<P.min(0)).any(): continue
    q,d,_=trimesh.proximity.closest_point(m,P);i=d.argmin();o.append((round(float(d[i]),1),n,q[i].round(1).tolist(),bool(m.is_watertight and m.contains(P).any())))
  return sorted(o,key=lambda v:v[0])[:8]
for nm,a,b,r in(('안쪽 17.5 Ø5',w1+.5,w1+17.5,2.5),('바깥 6 Ø12 (받침 날개)',w0-6,w0-.5,6),('바깥 15 Ø7 (선)',w0-15,w0-.5,3.5)):
  print(nm);[print('  ',*v) for v in near(a,b,r)]
