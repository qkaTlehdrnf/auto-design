from dyn import *
for WL in(1.,.6,.35):
  for UX in(4.,6.):
    for FF in(0.,1.):
      for tl in(0.,.1):
        r=[]
        for k in(0,1,2):
            o=mc(600 if k else 100,k,0,TT+TR+.1,0,np.radians(tl),True,1,WL,UX,FF);r.append([int((o[:,1]==q).sum()) for q in range(5)])
        print(WL,UX,FF,tl,r,flush=True)
