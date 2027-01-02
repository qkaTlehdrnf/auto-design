"""문 강판 (테 + 경첩판) 만으로 걸기 시험을 버티는지: 2차 사면체 선형 탄성 (gmsh + scikit-fem). 플라스틱·유리는 세지 않음 (나쁜 쪽).
경첩 Ø10 꼴: 핀을 문 쪽 눈과 한 몸으로 보고, 부시 가운데 (530 ±75) 의 폭 4 띠에서 반지름 방향만 잡음 (기울어짐은 안 막음: 핀에 나쁜 쪽). 아래 띠만 z 도. 힘: 테의 걸쇠 쪽 끝. python3 frame_fem.py <크기 mm>"""
import sys,os,math,json,numpy as np
H="/mnt/project-files/dryer27/cad"; sys.path.insert(0,H); sys.dont_write_bytecode=True
import door_frame as d, cadquery as cq, gmsh
h=float(sys.argv[1]) if len(sys.argv)>1 else 3.; W="/tmp/ff_band.step"
import hinge10 as hg
V=cq.Vector; f=d.frame().translate(V(0,.1,0)); p=hg.eyes(d.plate(d.L(H+"/base24/hinge_door_base.step")),hole=False).fuse(hg.pin())   # 핀은 문 쪽 눈에 묶임 (눌림 나사)
s=p
for R,a,b in d.WELD:   # 레이저 비드 폭 1.2
    for q in((a,b),(-b,-a)): s=s.fuse(d.rev([(R-.6,-25.3),(R+.6,-25.3),(R+.6,-24.7),(R-.6,-24.7)],*q))
s=s.fuse(f); LID=len(sys.argv)>2
if LID: s=s.fuse(d.lid().translate(V(0,.1,0)))
print("덩어리",len(s.Solids()),"무게",round(s.Volume()*7.85e-3)); cq.exporters.export(cq.Workplane(obj=s),W)
gmsh.initialize(); gmsh.option.setNumber("General.Verbosity",1); gmsh.model.occ.importShapes(W); gmsh.model.occ.synchronize()
for k,v in(("Mesh.MeshSizeMax",h),("Mesh.MeshSizeMin",.6),("Mesh.MeshSizeFromCurvature",10),("Mesh.Algorithm3D",10)): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3); tg,xy,_=gmsh.model.mesh.getNodes(); X=xy.reshape(-1,3).T; ix=np.zeros(int(tg.max())+1,int); ix[tg.astype(int)]=np.arange(len(tg))
T=ix[gmsh.model.mesh.getElementsByType(4)[1].astype(int)].reshape(-1,4).T; gmsh.finalize()
from skfem import *
from skfem.models.elasticity import linear_elasticity,lame_parameters
u=np.unique(T); m_=np.full(X.shape[1],-1); m_[u]=np.arange(len(u)); X=X[:,u]; T=m_[T]
m=MeshTet(X,T); B=Basis(m,ElementVector(ElementTetP2())); E,nu=206000.,.3; lam,mu=lame_parameters(E,nu)
K=linear_elasticity(lam,mu).assemble(B); print("절점",X.shape[1],"요소",T.shape[1],"자유도",B.N,flush=True)
D=B.doflocs; R=np.hypot(D[0]-597.5,D[1]+22.); z=D[2]; bf=m.boundary_facets(); bd=np.zeros(B.N,bool); bd[B.get_dofs(bf).flatten()]=True
eye=bd&(R<6.05); c=np.zeros(B.N,int); c[B.split_indices()[0]]=0
comp=np.empty(B.N,int)
for i in range(3): comp[B.split_indices()[i]]=i
nv=B.split_indices()[0].size; bore=bd&(R<5.05)&(R>4.9)&(abs(abs(D[2]-530)-75)<2.); import scipy.sparse as sp   # 눈 안쪽 면: 반지름 방향만 잡음 (핀 둘레로는 돎)
ix_,iy_,iz_=B.split_indices(); mk=bore[ix_]; gx,gy=ix_[mk],iy_[mk]; nx=(D[0][gx]-597.5)/R[gx]; ny=(D[1][gx]+22.)/R[gx]; kp=2e5
K=K+sp.coo_matrix((np.r_[kp*nx*nx,kp*ny*ny,kp*nx*ny,kp*nx*ny],(np.r_[gx,gy,gx,gy],np.r_[gx,gy,gy,gx])),shape=K.shape).tocsr()
low=iz_[mk&(D[2][iz_]<530)]; tip=bd&(D[0]<100.); import pypardiso; near=lambda P,r:np.any([np.hypot(D[0]-x,D[2]-zz)<r for x,zz in P],0)&bd
LT=near(d.LATCH,3.2); BW=near(d.BOWL+d.GLASS,3.2); res={}; cen=X[:,T].mean(1); sol=pypardiso.PyPardisoSolver()
def go(fixY): 
    fx=np.r_[low,np.where((LT if fixY else tip)&(comp==1))[0]]; I=np.setdiff1d(np.arange(B.N),fx); return I,K.tocsr()[I][:,I]
Z=go(False); Y=go(True) if not os.environ.get('ONLY') else None
CASE=[("걸기 150 N + 세탁기 문 무게 15.3",0,[(tip,2,-(78.6+15.3)/.5025)]),("걸기 220 N + 건조기 문 무게",0,[(tip,2,-(115.3+9.2)/.5025)]),("걸기 220 N + 세탁기 문 무게 15.3",0,[(tip,2,-(115.3+15.3)/.5025)]),("문 무게만 (건조기)",0,[(tip,2,-9.2/.5025)]),
 ("세탁기 물 (걸쇠 반력 281 N, 나사 여덟에 나눔)",1,[(BW,1,-562.)]),("세탁기 물 + 끝 당김 200 N",1,[(BW,1,-562.),(tip,1,-200.)]),("잠긴 문 당김 550 N (끝)",1,[(tip,1,-550.)])]
CASE=[c for c in CASE if os.environ.get('ONLY','') in c[0]]
for nm,cy,Fs in CASE:
    I,S=(Y if cy else Z); b=np.zeros(B.N)
    for msk,ax,F in Fs: j=np.where(msk&(comp==ax))[0]; b[j]+=F/len(j)
    F=Fs[-1][2]; U=np.zeros(B.N); U[I]=sol.solve(S,b[I]); j=np.where((bd)&(comp==Fs[0][1]))[0] if cy else j
    G=B.interpolate(U).grad; e=.5*(G+np.swapaxes(G,0,1)); tr=e[0,0]+e[1,1]+e[2,2]; sg=2*mu*e
    for i in range(3): sg[i,i]+=lam*tr
    q=sg-np.eye(3)[:,:,None,None]*(sg[0,0]+sg[1,1]+sg[2,2])/3; vm=np.sqrt(1.5*(q**2).sum((0,1))).mean(-1); o=np.argsort(-vm)
    far=[k for k in o if (abs(cen[1,k]+25)>.8 or min(abs(math.hypot(cen[0,k]-343,cen[2,k]-530)-R) for R,_,_ in d.WELD)>2.5)][:1][0]; fr=(np.hypot(cen[0]-343,cen[2]-530)<249)&(cen[1]>-24.95)
    ff=np.where(fr)[0][np.argmax(vm[fr])]; rc=np.hypot(cen[0]-597.5,cen[1]+22); pn=np.where(rc<5.0)[0]; pk=pn[np.argmax(vm[pn])]; ey=np.where((rc>5.1)&(cen[0]>560))[0]; ek=ey[np.argmax(vm[ey])]
    res[nm]=dict(힘=round(F),처짐_최고_mm=round(float(np.abs(U[j]).max()),2),응력_최고_MPa=round(float(vm[o[0]])),자리=[round(v) for v in cen[:,o[0]]],용접점_밖_최고=round(float(vm[far])),용접밖_자리=[round(v) for v in cen[:,far]],q999=round(float(np.quantile(vm,.999))),핀=[round(float(vm[pk]))]+[round(v) for v in cen[:,pk]],눈과_경첩판=[round(float(vm[ek]))]+[round(v) for v in cen[:,ek]],테_최고=round(float(vm[ff])),테_자리=[round(v) for v in cen[:,ff]]); print(nm,res[nm],flush=True)

fe=np.where((cen[1]>-24.9)&(np.hypot(cen[0]-343,cen[2]-530)<249)&(np.hypot(cen[0]-597.5,cen[1]+22)>10))[0]
Bs=Basis(m,ElementVector(ElementTetP2()),elements=fe); f=linear_elasticity(lam,mu).assemble(Bs)@U
oth=np.setdiff1d(np.arange(T.shape[1]),fe); it=np.zeros(B.N,bool); it[np.intersect1d(np.unique(B.element_dofs[:,fe]),np.unique(B.element_dofs[:,oth]))]=True; print('경계 y',D[1][it].min().round(2),D[1][it].max().round(2))

rr=np.hypot(D[0]-343,D[2]-530); an=np.degrees(np.arctan2(abs(D[2]-530),D[0]-343)); W=it&(an>29.)&(an<58.6)&(rr<249.5)
RS=np.array([w[0] for w in d.WELD]); wid=np.argmin(np.where(an[:,None]<48.5,np.array([0,99,99]),np.array([99,0,0]))+abs(rr[:,None]-RS),1)
S=np.zeros(3)
for nm,up in(("위",1),("아래",-1)):
    for j,(R,a,b) in enumerate(d.WELD):
        sel=W&(up*(D[2]-530)>0)&(wid==j); F=np.array([f[sel&(comp==k)].sum() for k in range(3)]); S+=F; print(nm,R,"(%g~%g도)"%(a,b),F.round(),"합",round(float(np.linalg.norm(F))))
print("용접 줄 여섯의 합 (z 는 약 260 이어야 함)",S.round(1))
