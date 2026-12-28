from fem import *
import time
SetNumThreads(1)
m=M2(rail2d('lane',groove=.024),.05,3); print(m.mesh.ne,m.fes.ndof)
for z in(-.1,0,.6,1.25,2.5):
    t=time.time(); r=m.solve(1.9e6,z=z); print(z,np.round(np.array(r[:3])/1e6,4),r[3],round(time.time()-t,1),flush=True)
