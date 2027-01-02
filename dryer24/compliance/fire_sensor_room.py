import trimesh,sys,numpy as np
D=sys.argv[1];H,F,S=[trimesh.load(D+n+'.stl',force='mesh') for n in('lint_housing','lint_filter','ntc_fire')]
for n in('ntc_fire','ntc_air_out','thermal_fuse'):
  try:print(n,trimesh.load(D+n+'.stl',force='mesh').bounds.round(1).tolist())
  except Exception as e:print(n,'x')
print('F',F.bounds.round(1).tolist(),'H',H.bounds.round(1).tolist())
x0=S.bounds[0][0];c=S.bounds.mean(0)
Y=np.arange(62,91,2.);Z=np.arange(int(H.bounds[0][2])+6,H.bounds[1][2],4.)
th=np.linspace(0,2*np.pi,13)[:-1]
def first(m,y,z):
  o=[(x0-2.6,y+r*np.cos(t),z+r*np.sin(t)) for r in(0.1,3.5) for t in th]
  l,ri,_=m.ray.intersects_location(o,[(-1,0,0)]*len(o));return (x0-l[:,0]).min() if len(l) else 999
def wall(y,z):
  l,_,_=H.ray.intersects_location([(x0+3,y,z)],[(-1,0,0)]);a=sorted(x0-l[:,0]);return len(a)>1 and abs(a[0])<.3 and abs(a[1]-2.5)<.3
print('벽 2.5 뒤로 Ø7 몸통이 안으로 갈 수 있는 거리 (벽 바깥에서, mm; -- 는 그 자리 벽이 평평한 2.5 가 아님)')
print('z\\y',*[f'{y:4.0f}' for y in Y])
for z in Z[::-1]:
  print(f'{z:4.0f}',*[f'{min(first(F,y,z),first(H,y,z),99):4.0f}' if wall(y,z) else '  --' for y in Y])
