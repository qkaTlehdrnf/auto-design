"""손잡이·몸통 선형 해석: body_fea.py 가 쓴 m.inp 를 읽어 2차 사면체를 MKL Pardiso (대칭) 로 품 (CalculiX 직접법은 15 GB 를 넘고, 반복법 둘은 수렴이 너무 느림)."""
import numpy as np,scipy.sparse as sp,json,os,time
os.chdir(os.path.expanduser('~/w/v22/fea_body')); t=time.time(); sec=None; N={};E=[];FIX=[];CL=[];buf=[]
for l in open('m.inp'):
    if l[0]=='*': sec=l.strip(); continue
    v=l.strip().rstrip(',').split(',')
    if sec.startswith('*NODE,NSET'): N[int(v[0])]=[float(x) for x in v[1:]]
    elif sec.startswith('*ELEMENT'):
        buf+=[int(x) for x in v]
        if len(buf)==11: E.append(buf[1:]); buf=[]
    elif sec=='*NSET,NSET=FIX': FIX.append(int(v[0]))
    elif sec=='*CLOAD': CL.append((int(v[0]),int(v[1]),float(v[2])))
ids=np.array(sorted(N)); X=np.array([N[i] for i in ids]); mp=np.zeros(ids.max()+1,int); mp[ids]=np.arange(len(ids)); E=mp[np.array(E)]; n=len(X); print(n,len(E),time.time()-t,flush=True)
Em,nu=2600.,.38; lam=Em*nu/(1+nu)/(1-2*nu); mu=Em/2/(1+nu); D=np.zeros((6,6)); D[:3,:3]=lam; D[range(3),range(3)]+=2*mu; D[range(3,6),range(3,6)]=mu
a,b=.5854101966,.1381966011; GP=np.array([[a,b,b,b],[b,a,b,b],[b,b,a,b],[b,b,b,a]]); pr=[(0,1),(1,2),(2,0),(0,3),(1,3),(2,3)]
Xc=X[E[:,:4]]; J=np.stack([Xc[:,1]-Xc[:,0],Xc[:,2]-Xc[:,0],Xc[:,3]-Xc[:,0]],2); _v=np.abs(np.linalg.det(J))/6; print('납작한 요소 뺌',int((_v<1e-7).sum()),'/',len(E)); E=E[_v>=1e-7]; Xc=X[E[:,:4]]; J=np.stack([Xc[:,1]-Xc[:,0],Xc[:,2]-Xc[:,0],Xc[:,3]-Xc[:,0]],2); V=np.abs(np.linalg.det(J))/6; Ji=np.linalg.inv(J); dL=np.zeros((len(E),4,3)); dL[:,1:]=Ji; dL[:,0]=-Ji.sum(1)
EF=np.where(Xc[:,:,0].mean(1)<-57,6000/2600.,1.)   # 뒤 손잡이 몸은 PA66-GF30 (습기 먹은 값 E 6000, 일반값), 나머지 PC/ABS 2600
_m=Xc.mean(1); ST=np.zeros(len(E),bool)        # 나사 (강철) 여섯
for _a in np.radians((0,50,100,150,170,190,210,260,310)):
    _r=_m[:,0]*np.cos(_a)+_m[:,1]*np.sin(_a); _t=-_m[:,0]*np.sin(_a)+_m[:,1]*np.cos(_a); _d=np.hypot(_t,_m[:,2]-54.6); ST|=(_r>45.7)&(_r<54.75)&((_d<1.45)|((_r>53.5)&(_d<3.51)))
EF[ST]=205000/2600.
def B(L):
    g=np.concatenate([(4*L[None,:,None]-1)*dL,np.stack([4*(L[i]*dL[:,j]+L[j]*dL[:,i]) for i,j in pr],1)],1); Bm=np.zeros((len(E),6,30)); x,y,z=g[...,0],g[...,1],g[...,2]
    Bm[:,0,0::3]=x;Bm[:,1,1::3]=y;Bm[:,2,2::3]=z;Bm[:,3,0::3]=y;Bm[:,3,1::3]=x;Bm[:,4,1::3]=z;Bm[:,4,2::3]=y;Bm[:,5,0::3]=z;Bm[:,5,2::3]=x; return Bm
Ke=np.zeros((len(E),30,30))
for L in GP: b_=B(L); Ke+=np.einsum('eki,kl,elj,e->eij',b_,D,b_,V/4*EF,optimize=True)
ed=(E[:,:,None]*3+np.arange(3)).reshape(len(E),30); K=sp.coo_matrix((Ke.ravel(),(np.repeat(ed,30,1).ravel().astype(np.int32),np.tile(ed,30).ravel().astype(np.int32))),(3*n,3*n)).tocsr(); del Ke; f=np.zeros(3*n)
for i,d,v in CL: f[3*mp[i]+d-1]+=v
fx=mp[np.array(FIX)]; free=np.ones(3*n,bool); free[(fx[:,None]*3+np.arange(3)).ravel()]=False; _un=np.ones(n,bool); _un[np.unique(E)]=False; print('요소 없는 절점',int(_un.sum())); free[(np.where(_un)[0][:,None]*3+np.arange(3)).ravel()]=False; nf=np.ones(n,bool); nf[fx]=False; A=K[free][:,free].tocsr(); A=sp.triu(A).tocsr(); A.sort_indices(); print('조립',time.time()-t,A.nnz,flush=True)
from pypardiso import PyPardisoSolver
S=PyPardisoSolver(mtype=2); S.set_iparm(1,1); S.set_iparm(2,int(os.environ.get("ORD","3"))); S.set_phase(13); x=np.asarray(S._call_pardiso(A,f[free])).ravel(); q=A@x+A.T@x-A.diagonal()*x-f[free]; r=[np.linalg.norm(f[free]),np.linalg.norm(q)]; print('남은 비율',r[1]/r[0],time.time()-t,flush=True)
S.free_memory(everything=True); del A,S; import gc; gc.collect()
u=np.zeros(3*n); u[free]=x
ue=u[ed]; s=sum(np.einsum('kl,eli,ei->ek',D,B(L),ue,optimize=True) for L in GP)/4*EF[:,None]; vm=np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3:]**2).sum(1)); c=Xc.mean(1)
vms=vm.copy(); vm[ST]=0; o=np.argsort(-vm); pk=[]
for i in o[:5000]:
    if all(np.linalg.norm(c[i]-c[j])>8 for j in pk): pk.append(i)
    if len(pk)>7: break
q_=(c[:,2]>49.9)&(c[:,2]<50.25)&(np.hypot(c[:,0],c[:,1])>53)&(c[:,0]<-40); print('뒤 맞댄 면 zz',int(q_.sum()),[(a_,round(float((s[q_&(abs(np.degrees(np.arctan2(c[:,1],-c[:,0]))-a_)<6),2]).mean()),1)) for a_ in (-33,-22,-11,0,11,22,33)]); U=u.reshape(-1,3); srt=np.argsort(vm); cv=np.cumsum(V[srt])/V.sum(); Rf=(K@u-f).reshape(-1,3)[fx].sum(0)
bk=(c[:,0]<-57)&~ST; gp=ST; mx=lambda m:[round(float(vm[m].max()),1),round(float(np.percentile(vm[m],99.9)),1)]
res=dict(뒤손잡이몸_최대와999=mx(bk),몸통과머리_최대와999=mx(~bk&~gp),이음나사_최대=round(float(vms[ST].max()),1),절점=n,요소=len(E),최대응력_요소평균MPa=round(float(vm.max()),1),부피999=round(float(vm[srt][np.searchsorted(cv,.999)]),1),최대변위mm=round(float(np.linalg.norm(U,axis=1).max()),2),반력N=[round(float(q),2) for q in Rf],남은비율=float(r[-1]/r[0]),뜨거운곳=[[round(float(vm[i]),1)]+[round(float(q),1) for q in c[i]] for i in pk])
np.savez('sol.npz',U=U,X=X,E=E,vm=vm)
print(json.dumps(res,ensure_ascii=False)); json.dump(res,open('/root/w/v22/body.json','w'),ensure_ascii=False,indent=1)
