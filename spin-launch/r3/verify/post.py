import numpy as np
from dyn5 import *
for i,nm in ((3,'two'),(4,'loss2')):
    o=np.load('/home/user/w/v3/mc%d.npy'%i); hit=o[:,7]>=0
    z=o[:,0]; zone=dict(A=(z<.4).mean(),mid=((z>.4)&(z<2.1)).mean(),B=(z>2.1).mean())
    print(nm,'위치 비율',zone,'충돌 z',np.round(np.percentile(z[hit],[0,25,50,75,100]),2),'충돌 시각',np.round(np.percentile(o[hit,7],[0,25,50,75,100]),2),'x',np.round(o[hit][:5,2:4],3), 'pitch',np.percentile(o[hit,5],[0,50,100]))
    if i==3:
        E=~hit; td=o[:,13]
        for a in np.arange(0,1.2,.1):
            w=(td>=a)&(td<a+.1); c,_=classify(o[w],.0017453); print(round(a,1),{k:int((c==k).sum()) for k in('A','미결정','B','B 흔들림','충돌/이탈')})
