import numpy as np,sys
d=np.load('/home/user/w/r3s/%s.npz'%sys.argv[1]); X,H,Q=d['X'],d['H'],d['Q']; c=np.r_[X[H[:,:8]].mean(1),X[Q[:,:6]].mean(1)]
for a in np.arange(-6000,4000,500):
    r=[]
    for m in('strap','plate','rib','ring'):
        k=np.where((d['mat']==m)&(c[:,1]>=a)&(c[:,1]<a+500))[0]
        if len(k): i=k[d['net'][k].argmax()]; r.append('%s net %.0f pk %.0f @%s'%(m,d['net'][i],d['pk'][k].max(),c[i].round().astype(int).tolist()))
    print(a,' | '.join(r))
