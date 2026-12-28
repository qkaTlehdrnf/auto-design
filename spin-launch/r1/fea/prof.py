import numpy as np,sys
d=np.load(sys.argv[1]+'.npz');X,U,N,P,mat=d['X'],d['U'],d['net'],d['pk'],d['mat']
c=np.r_[X[d['H'][:,:8]].mean(1),X[d['Q'][:,:6]].mean(1)]
for y in range(-4000,4001,500):
    o=[]
    for q in [(409,0),(0,409),(-705,75),(-705,650)]:
        i=np.argmin((X[:,0]-q[0])**2+(X[:,2]-q[1])**2+(X[:,1]-y)**2);o.append(np.round(U[i],1).tolist())
    m=abs(c[:,1]-y)<250; print(y,o,{k:(int(N[m&(mat==k)].max()),int(P[m&(mat==k)].max())) if (m&(mat==k)).any() else 0 for k in('plate','rib','strap')})
