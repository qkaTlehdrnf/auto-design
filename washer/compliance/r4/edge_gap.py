# 닫힌 문의 쇠·유리 모서리 ~ 앞판·막이·고정 경첩: 축에서 40~110 mm, 문 높이 전체. 인자: STL 폴더
import trimesh,sys,numpy as np
D=sys.argv[1];L=lambda n:trimesh.load(f'{D}/{n}.stl',force='mesh')
fx={n:L(n) for n in('front_panel','finger_guard','hinge_fixed')}
for dn in('door_inner','door_bowl','door_ring','door_frame','hinge_door'):
  m=L(dn);p=trimesh.sample.sample_surface(m,400000,seed=1)[0];p=np.vstack([p,m.vertices]);r=np.hypot(p[:,0]-525,p[:,1]+22)
  for a,b in((40,60),(60,80),(80,110)):
    q=p[(r>=a)&(r<b)]
    if not len(q): continue
    for fn,f in fx.items():
      lo=f.bounds[0]-20;hi=f.bounds[1]+20;s=q[((q>lo)&(q<hi)).all(1)]
      if not len(s): continue
      if len(s)>15000:
        from scipy.spatial import cKDTree
        fp=np.vstack([trimesh.sample.sample_surface(f,500000,seed=2)[0],f.vertices]);d=cKDTree(fp).query(s)[0];s=s[np.argsort(d)[:300]]
      c,d,_=trimesh.proximity.closest_point(f,s);i=d.argmin()
      if d[i]<8: print(dn,a,b,fn,round(d[i],2),s[i].round(1),c[i].round(1))
