import pickle,numpy as np
from scipy.spatial import cKDTree as K
D=pickle.load(open('r.pkl','rb'));F=[f for f in D if f.startswith(('front_panel','finger_guard','hinge_fixed','door_gasket','hinge_tap','scr_hfix','scr_tap','plug'))]
M=[m for m in D if m not in F and not m.startswith('door_trim')]
T={f:K(D[f][0]) for f in F}
for dx,dy,dz in((0,0,0),(1.1,.8,-.9)):
 for m in M:
  p=D[m][0];r=np.hypot(p[:,0]-597.5,p[:,1]+22);p=p[(r<40)&(r>17)&(abs(p[:,2]-530)<130)]
  if not len(p):continue
  for f in F:
   o=[]
   for a in(0,3,6,10,20):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a));x,y=p[:,0]-597.5,p[:,1]+22
    q=np.stack([x*c-y*s+597.5+dx,x*s+y*c-22+dy,p[:,2]+dz],1);d,_=T[f].query(q,distance_upper_bound=18);i=d.argmin()
    if d[i]<13.5:o.append(f'{a}:{d[i]:.2f}@{(q[i]-[597.5,0,530]).round(0).astype(int).tolist()}')
   if o:print((dx,dy,dz),m,'~',f,*o,flush=True)
