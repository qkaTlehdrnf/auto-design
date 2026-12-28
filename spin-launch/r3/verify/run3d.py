from fem3d import *
SetNumThreads(1)
c={'base':dict(I=1.7e6,z0=0.,kind='base',face=-.79,groove=0,move=False),'A':dict(I=1.72e6,z0=-.1),'mid':dict(I=1.72e6,z0=1.25),'B':dict(I=1.72e6,z0=2.6)}[sys.argv[1]]
t=time.time(); d=run(**c,hf=.12,ha=.10); d['sec']=time.time()-t; d['case']=sys.argv[1]; json.dump(d,open('/home/user/w/v3/d3_%s.json'%sys.argv[1],'w'),default=float); print(d,flush=True)
