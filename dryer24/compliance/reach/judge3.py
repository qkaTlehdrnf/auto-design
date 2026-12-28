
import numpy as np
from scipy import ndimage as nd
from skimage.graph import MCP_Geometric
z=np.load('/tmp/occ2.npz');o0=z['occ'];hv=z['hv'];x0,y0,z0=100,-12,22
def wall(o,ztop,yend,fold):
  o=o.copy()
  o[46:49,3-y0:int(yend)-y0,33-z0:ztop-z0]=True
  if fold: o[46-5:49,int(yend)-y0-2:int(yend)-y0,33-z0:ztop-z0]=True
  return o
hp=np.argwhere(hv&(nd.binary_erosion(hv)==0))[::5]
def cap(o,x=106):
  o=o.copy(); o[x-x0:49,3-y0:37-y0,134-z0:136-z0]=True; return o
C=cap(wall(o0,136,36.5,False))
print('갓과 겹침 z134:',[(k,int(o0[6:46,3-y0:37-y0,134-z0:136-z0].sum()))for k in('occ',)])
def rw(o,zt,x=456):
  o=o.copy(); r=o0[x-x0:x+2-x0,3-y0:37-y0,38-z0:zt-z0]; print('오른벽',x,zt,'다른 부품과 겹침 칸',int(r.sum()),'/',r.size); o[x-x0:x+2-x0,3-y0:37-y0,37-z0:zt-z0]=True; return o
def ext(o,x2):
  o=o.copy(); o[456-x0:x2-x0,2-y0:30-y0,36-z0:38-z0]=True; o[456-x0:x2-x0,28-y0:30-y0,26-z0:37-z0]=True; o[456-x0:x2-x0,2-y0:4-y0,31-z0:37-z0]=True; return o
L=wall(o0,200,36.5,False); print('왼벽 200 겹침',int(o0[46:49,3-y0:36-y0,112-z0:200-z0].sum()))
for zt in (170,180,190): pass
for nm,o in (('왼200+오른벽 100',rw(L,100)),('왼180+오른벽 140',rw(wall(o0,180,36.5,False),140)),('왼200+덮개 x500',ext(L,500)),('왼200+덮개 x540',ext(L,540 if x0+o0.shape[0]>540 else 478)),('왼160갓+오른벽 140',rw(cap(wall(o0,160,36.5,False)),140))):
  dist=nd.distance_transform_edt(~o); dh=nd.distance_transform_edt(~hv)
  for d in (5.6,8.6,12.0):
    X=np.arange(159+d/2,441-d/2+.1,5); Z=np.arange(43+d/2,244-d/2+.1,5)
    G=np.array([(x-x0-.5,-6-y0,q-z0-.5) for x in X for q in Z])
    best=1e9;cnt=0;arg=None
    for q in hp[::2]:
      v=q-G;L=np.linalg.norm(v,axis=1);ok=L<112
      if not ok.any(): continue
      g=G[ok];LL=L[ok];vv=v[ok]/LL[:,None]
      P=g[:,None]+vv[:,None]*np.arange(0,112)[None,:,None]
      I=np.clip(np.rint(P).astype(int),0,np.array(o.shape)-1)
      bad=dist[I[...,0],I[...,1],I[...,2]]<d/2-.5
      stop=np.where(bad.any(1),bad.argmax(1),999)
      rem=np.maximum(LL-d/2-np.minimum(stop,LL),0)
      cnt+=rem.min()<=0.5
      if rem.min()<best: best=rem.min();arg=(q+[x0,y0,z0]).tolist()
    # 굽는 손가락: 구 중심이 구멍에서 80 mm 길이 안에 갈 수 있는 자리
    free=dist>=d/2-.5
    cost=np.where(free,1.0,-1)
    st=[tuple(p) for p in np.rint(np.array([(x-x0,-3-y0,q-z0) for x in np.arange(159+d/2,441-d/2,3) for q in np.arange(43+d/2,244-d/2,3)])).astype(int) if free[tuple(p)]]
    c,_=MCP_Geometric(cost,fully_connected=True).find_costs(st)
    m=np.where(c<=80,dh,1e9);a=np.unravel_index(m.argmin(),m.shape)
    print(nm,'Ø',d,'| 곧은 막대: 닿는 점',int(cnt),'/',len(hp),'남는 틈',round(float(best),1),arg,'| 굽힘 80mm: 틈',round(float(m.min()-d/2),1),(np.array(a)+[x0,y0,z0]).tolist(),flush=True)
