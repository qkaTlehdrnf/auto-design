import numpy as np,json
z=np.load('fea_body/sol.npz'); U,X,E=z['U'],z['X'],z['E']; c=X[E[:,:4]].mean(1)
m=(abs(c[:,1])>37.74)&(abs(c[:,1])<38.01)&(c[:,0]>49.5)&(c[:,0]<87.1)&(c[:,2]>5.9)&(c[:,2]<44.1); E=E[m]; c=c[m]
P=X[E[:,:4]]; J=(P[:,1:]-P[:,:1]).transpose(0,2,1); V=abs(np.linalg.det(J))/6; ok=V>1e-7; E,c,J,V=E[ok],c[ok],J[ok],V[ok]
Ji=np.linalg.inv(J); dL=np.zeros((len(E),4,3)); dL[:,1:]=Ji; dL[:,0]=-Ji.sum(1); L=np.full(4,.25); pr=[(0,1),(1,2),(2,0),(0,3),(1,3),(2,3)]
g=np.concatenate([(4*L[None,:,None]-1)*dL,np.stack([4*(L[i]*dL[:,j]+L[j]*dL[:,i]) for i,j in pr],1)],1); H=np.einsum('eai,eaj->eij',U[E],g); e=(H+H.transpose(0,2,1))/2
la=2600*.38/1.38/.24; mu=2600/2.76; s=2*mu*e; tr=np.trace(e,axis1=1,axis2=2); s[:,range(3),range(3)]+=la*tr[:,None]
t=np.hypot(s[:,0,1],s[:,1,2]); p=np.maximum(0,s[:,1,1]); o=np.argsort(t); w=np.cumsum(V[o])/V.sum(); o2=np.argsort(p); w2=np.cumsum(V[o2])/V.sum()
r=dict(요소=len(E),전단평균=round(float((t*V).sum()/V.sum()),2),전단95=round(float(t[o][np.searchsorted(w,.95)]),1),전단최대=round(float(t.max()),1),벗김95=round(float(p[o2][np.searchsorted(w2,.95)]),1),벗김최대=round(float(p.max()),1),자리=[round(float(q),1) for q in c[p.argmax()]]); print(r)
b=json.load(open('body.json')); b['접착면MPa']=r; json.dump(b,open('body.json','w'),ensure_ascii=False,indent=1)
