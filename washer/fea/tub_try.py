"""수조 뒤쪽 (PP-GF30) + 알루미늄 베어링통: 탈수 1,400 rpm 에서 도는 베어링 반력 (dyn.json). 앞 이음 테에서 고정 (추가 달린 앞쪽이 무거워서), C3D10, PARDISO."""
import gmsh,numpy as np,json,os,sys,time
HH=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HH,HH+'/..']
from spec import *
import solve as S
h=float(sys.argv[1]) if len(sys.argv)>1 else 7.0; R=json.load(open(HH+'/../dyn.json')); t0=time.time()
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',4); o=gmsh.model.occ
a=o.importShapes(HH+'/../cad/parts/tub_rear.step'); b=o.importShapes(HH+'/../cad/parts/bearing_housing.step'); o.fragment(a,b); o.synchronize()
V=[t for _,t in gmsh.model.getEntities(3)]; bb={t:gmsh.model.getBoundingBox(3,t) for t in V}; al=[t for t in V if bb[t][3]-bb[t][0]<100]; pl=[t for t in V if t not in al]
f=gmsh.model.mesh.field; f.add('MathEval',1); f.setString(1,'F',f'{h}-({h}-3.2)*exp(-((x-300)^2+(z-440)^2)/110^2)'); f.setAsBackgroundMesh(1)
for k,v in {'Mesh.MeshSizeExtendFromBoundary':0,'Mesh.MeshSizeFromPoints':0,'Mesh.MeshSizeFromCurvature':0,'Mesh.Algorithm3D':10,'Mesh.MeshSizeMin':1.2}.items(): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
nt,nc,_=gmsh.model.mesh.getNodes(); X0=nc.reshape(-1,3); E=[];lab=[]
for t in V:
    ty,_,n=gmsh.model.mesh.getElements(3,t)
    for i,k in enumerate(ty):
        if k==11: e=n[i].reshape(-1,10); E.append(e); lab.append(np.full(len(e),t in al))
E=np.vstack(E).astype(int);lab=np.concatenate(lab); gmsh.finalize()
u=np.unique(E); mp=np.zeros(nt.max()+1,int); pos=np.zeros(nt.max()+1,int); pos[nt.astype(int)]=np.arange(len(nt)); mp[u]=np.arange(len(u)); X=X0[pos[u]]; E=mp[E]
print('요소',len(E),'마디',len(X),'자유도',3*len(X),'%.0f s'%(time.time()-t0),flush=True)
D=np.where(lab[:,None,None],S.Dm(71000,.33),S.Dm(4000,.38)); K=S.assemble(X,E,D); print('강성',K.nnz,'%.0f s'%(time.time()-t0),flush=True)
loc=X-[CX,0,CZ]; r=np.hypot(loc[:,0],loc[:,2]); aln=np.zeros(len(X),bool); aln[np.unique(E[lab])]=1
def seat(B): return np.where(aln&(abs(r-36)<.06)&(X[:,1]>B['y0']+.5)&(X[:,1]<B['y0']+B['B']-.5))[0]
s1,s2=seat(BF),seat(BR); print('자리 마디',len(s1),len(s2))
fix=np.where(X[:,1]<Y_TS+.01)[0]; fx=(3*fix[:,None]+np.arange(3)).ravel()
def load(ns,ang,F):
    d=np.array([math.cos(ang),0,math.sin(ang)]); c=np.maximum(loc[ns]@d/36,0); w=c/(c*c).sum()*F; f=np.zeros((len(X),3)); f[ns]=(w*1)[:,None]*(loc[ns]*[1,0,1]/36); return f
k=[q for q in R if q.startswith('B')][0]; F1,F2=R[k]['brg_front'][0],R[k]['brg_rear'][0]
N=12; rhs=np.stack([(load(s1,2*math.pi*i/N,F1)+load(s2,2*math.pi*i/N+math.pi,F2)).ravel() for i in range(N)],1)
U=S.solve(K,rhs,fx); print('풀이 %.0f s'%(time.time()-t0),flush=True)
SS=np.stack([S.stress(X,E[~lab],S.Dm(4000,.38),U[:,i]) for i in range(N)]); SA=np.stack([S.stress(X,E[lab],S.Dm(71000,.33),U[:,i]) for i in range(N)])
def p1(s):
    m=np.zeros(s.shape[:-1]+(3,3)); m[...,0,0]=s[...,0];m[...,1,1]=s[...,1];m[...,2,2]=s[...,2];m[...,0,1]=m[...,1,0]=s[...,3];m[...,1,2]=m[...,2,1]=s[...,4];m[...,0,2]=m[...,2,0]=s[...,5]; return np.linalg.eigvalsh(m)[...,-1]
amp=np.stack([p1(SS[i]) for i in range(N)]).max(0); aa=np.stack([S.vm(SA[i]) for i in range(N)]).max(0)
pn=np.unique(E[~lab]); v=amp[pn]; fixz=X[pn][:,1]>Y_TS+15; v=v*fixz
tip=np.linalg.norm(U.reshape(-1,3,N)[s2].mean(0),axis=0).max(); tilt=np.abs(U.reshape(-1,3,N)[s2].mean(0)-U.reshape(-1,3,N)[s1].mean(0)).max()/57
j=pn[v.argsort()[::-1][:5]]
res=dict(요소=len(E),자유도=3*len(X),F=[F1,F2],플라스틱_최고진폭=float(v.max()),p999=float(np.percentile(v,99.9)),p99=float(np.percentile(v,99)),알루미늄_최고=float(aa.max()),축_처짐_mm=float(tip),축_기울기_mrad=float(tilt*1e3),자리=[[round(float(q),1) for q in X[i]] for i in j])
print(json.dumps(res,ensure_ascii=False,indent=1)); json.dump(res,open(HH+f'/tub_h{h:g}.json','w'),ensure_ascii=False,indent=1)
np.savez_compressed(HH+'/tub.npz',X=X.astype('f4'),E=E[:,:4].astype('i4'),lab=lab,amp=np.where(aln,0,amp).astype('f4'),U=U[:,0].astype('f4'))
