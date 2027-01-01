import numpy as np, heapq
exec(open('/tmp/chk1.py').read().split("import pickle")[0])
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
h=.5; x0,x1,y0,y1,z0,z1=216,604,-26,18,772,854
N=[int((b-a)/h) for a,b in((x0,x1),(y0,y1),(z0,z1))]
lab=np.zeros(N,np.uint8); near=[]
for n in S:
  b=S[n].BoundingBox()
  if b.xmax<x0 or b.xmin>x1 or b.ymax<y0 or b.ymin>y1 or b.zmax<z0 or b.zmin>z1: continue
  near.append(n); I=IntCurvesFace_ShapeIntersector(); I.Load(S[n].wrapped,1e-4)
  v={'controller_pcb':2,'fire_buzzer':2,'harness_ui':2}.get(n,3 if n in('front_panel','top_panel','side_panel_R') else 1)
  for i in range(max(0,int((b.xmin-x0)/h)),min(N[0],int((b.xmax-x0)/h)+1)):
    for k in range(max(0,int((b.zmin-z0)/h)),min(N[2],int((b.zmax-z0)/h)+1)):
      I.Perform(gp_Lin(gp_Pnt(x0+i*h+.253,-900,z0+k*h+.247),gp_Dir(0,1,0)),0,2500)
      u=[]
      for c in sorted(I.Pnt(q).Y() for q in range(1,I.NbPnt()+1)):
        if not u or c-u[-1]>1e-3:u.append(c)
      for a,c in zip(u[::2],u[1::2]):
        ja,jc=max(0,int(np.ceil((a-y0)/h-.5))),min(N[1],int(np.floor((c-y0)/h-.5))+1)
        if jc>ja: lab[i,ja:jc,k]=np.maximum(lab[i,ja:jc,k],v)
print(near,flush=True); np.save('/tmp/esd.npy',lab)
