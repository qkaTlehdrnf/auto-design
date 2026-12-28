from fem3d import *
SetNumThreads(2)
with TaskManager():
    t=time.time(); print(run(1.7e6,0.,'base',face=-.79,groove=0,move=False,hf=.16,ha=.16),time.time()-t,flush=True)
