"""고정 경첩 (hinge_fixed) 만의 메시 해석. 앞 나사 머리 자리 넷 (y0, 반지름 2.75~4.9) 만 잡고 뒤판의 받침은 세지 않음 (나쁜 쪽). 앞판 0.8·뒤 보강판은 QA 가 함께."""
import sys,os,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import hinge10 as hg, cadquery as cq, gmsh
h=float(sys.argv[1]); W="/tmp/p27/hinge_fem.step"; cq.exporters.export(cq.Workplane(obj=hg.fixed()),W)
gmsh.initialize(); gmsh.option.setNumber("General.Verbosity",1); gmsh.model.occ.importShapes(W); gmsh.model.occ.synchronize()
for k,v in(("Mesh.MeshSizeMax",h),("Mesh.MeshSizeMin",.5),("Mesh.MeshSizeFromCurvature",16),("Mesh.Algorithm3D",10)): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3); tg,xy,_=gmsh.model.mesh.getNodes(); X=xy.reshape(-1,3).T; ix=np.zeros(int(tg.max())+1,int); ix[tg.astype(int)]=np.arange(len(tg))
T=ix[gmsh.model.mesh.getElementsByType(4)[1].astype(int)].reshape(-1,4).T; gmsh.finalize(); u=np.unique(T); m_=np.full(X.shape[1],-1); m_[u]=np.arange(len(u)); X=X[:,u]; T=m_[T]
from skfem import *
from skfem.models.elasticity import linear_elasticity,lame_parameters
import pypardiso
m=MeshTet(X,T); B=Basis(m,ElementVector(ElementTetP2())); lam,mu=lame_parameters(206000.,.3); K=linear_elasticity(lam,mu).assemble(B).tocsr(); D=B.doflocs; print("자유도",B.N)
comp=np.empty(B.N,int)
for i in range(3): comp[B.split_indices()[i]]=i
bd=np.zeros(B.N,bool); bd[B.get_dofs(m.boundary_facets()).flatten()]=True
fx=bd&(abs(D[1])<.01)&np.any([np.hypot(D[0]-x,D[2]-z)<4.9 for x,z in hg.SCR],0); I=np.setdiff1d(np.arange(B.N),np.where(fx)[0]); R=np.hypot(D[0]-hg.X0,D[1]-hg.Y0); sol=pypardiso.PyPardisoSolver(); S=K[I][:,I]; cen=X[:,T].mean(1); res={}
M=115.3+15.3; Fb=M/.150
def press(s,ax,F,b):   # 부시 구멍 반쪽에 코사인 눌림
    k=bd&(R<6.05)&(s*(D[2]-530)>67.9)&(s*(D[2]-530)<82.1)&(comp==ax); w=np.clip((D[ax]-(hg.X0 if ax==0 else hg.Y0))*np.sign(F),0,None)*k; b+=F*w/w.sum()
for nm,L in {"닫힌 쪽 220 N (좌우)":[(1,0,Fb),(-1,0,-Fb)],"90도 연 쪽 220 N (앞뒤)":[(1,1,-Fb),(-1,1,Fb)],"90도, 반대로":[(1,1,Fb),(-1,1,-Fb)],"물 찬 문 + 고객 200 N (앞으로 480 N)":[(1,1,-160.),(-1,1,-320.)]}.items():
    b=np.zeros(B.N); [press(*q,b) for q in L]; k=bd&(comp==2)&(R<9.05)&(abs(D[2]-612)<.01); b[k]-=283./k.sum()
    U=np.zeros(B.N); U[I]=sol.solve(S,b[I]); G=B.interpolate(U).grad; e=.5*(G+np.swapaxes(G,0,1)); tr=e[0,0]+e[1,1]+e[2,2]; sg=2*mu*e
    for i in range(3): sg[i,i]+=lam*tr
    q=sg-np.eye(3)[:,:,None,None]*(sg[0,0]+sg[1,1]+sg[2,2])/3; vm=np.sqrt(1.5*(q**2).sum((0,1))).mean(-1); o=int(np.argmax(vm)); far=np.where(cen[1]<-.5)[0]; a=far[np.argmax(vm[far])]
    ey=bd&(R<9.05); res[nm]=dict(최고=[round(float(vm[o]))]+[round(float(v)) for v in cen[:,o]],팔과_눈=[round(float(vm[a]))]+[round(float(v)) for v in cen[:,a]],눈_처짐_mm=round(float(np.abs(U[ey]).max()),3)); print(nm,res[nm],flush=True)
json.dump(dict(h=h,res=res),open(H+"/hinge_fem.json","w"),ensure_ascii=False,indent=1)
