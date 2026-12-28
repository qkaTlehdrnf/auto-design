from fem3d import *
SetNumThreads(2)
with TaskManager():
    for a in (dict(I=1.7e6,z0=0.,kind='base',face=-.79,groove=0,move=False),dict(I=1.9e6,z0=-.1),dict(I=1.9e6,z0=1.25)):
        t=time.time(); d=run(**a,hf=.10,ha=.085); d['sec']=time.time()-t; print(json.dumps(d,default=float),flush=True)
