"""드럼 구멍 무늬 (Ø3.5, 정삼각 피치 14) 부분 모델: 0.6 mm 판, 1/4 반복 칸. 원주 1, 축 0.0~0.5 응력비. 한 단위 응력 -> 최고 응력 배수."""
import gmsh,numpy as np,math,scipy.sparse as sp
from scipy.sparse.linalg import splu
d,p=3.5,14.0; a,b=p/2,p*math.sqrt(3)/2
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); o=gmsh.model.occ
r=o.addRectangle(0,0,0,a,b); h1=o.addDisk(0,0,0,d/2,d/2); h2=o.addDisk(a,b,0,d/2,d/2); o.cut([(2,r)],[(2,h1),(2,h2)]); o.synchronize()
gmsh.option.setNumber('Mesh.MeshSizeMax',.25); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',120); gmsh.option.setNumber('Mesh.ElementOrder',2); gmsh.model.mesh.generate(2)
nt,nc,_=gmsh.model.mesh.getNodes(); idx={int(t):i for i,t in enumerate(nt)}; X=nc.reshape(-1,3)[:,:2]
E=np.vectorize(idx.get)(gmsh.model.mesh.getElementsByType(9)[1].reshape(-1,6).astype(int)); gmsh.finalize()
Em,nu=200e3,.3; C=Em/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]])
def B(xe,l1,l2):
    l3=1-l1-l2; dN=np.array([[4*l1-1,0,1-4*l3,4*l2,-4*l2,4*(l3-l1)],[0,4*l2-1,1-4*l3,4*l1,4*(l3-l2),-4*l1]])
    J=dN@xe; g=np.linalg.solve(J,dN); M=np.zeros((3,12)); M[0,::2]=g[0];M[1,1::2]=g[1];M[2,::2]=g[1];M[2,1::2]=g[0]; return M,np.linalg.det(J)
I,J_,V=[],[],[]
for e in E:
    K=0
    for l1,l2 in((1/6,1/6),(2/3,1/6),(1/6,2/3)): M,dt=B(X[e],l1,l2); K=K+M.T@C@M*dt/6
    q=np.c_[2*e,2*e+1].ravel(); I.append(np.repeat(q,12)); J_.append(np.tile(q,12)); V.append(K.ravel())
n=2*len(X); K=sp.csc_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J_))),(n,n))
L,R,D,U=[np.where(abs(X[:,c]-v)<1e-6)[0] for c,v in((0,0),(0,a),(1,0),(1,b))]
def solve(ux,uy):
    u=np.zeros(n); u[2*R]=ux;u[2*U+1]=uy; fix=np.unique(np.r_[2*L,2*R,2*D+1,2*U+1]); fr=np.setdiff1d(np.arange(n),fix); u[fr]=splu(K[fr][:,fr]).solve(-K[fr][:,fix]@u[fix]); f=K@u
    S=[]
    for e in E:
        for l in((1,0),(0,1),(0,0)): M,_=B(X[e],*l); S.append(C@M@u[np.c_[2*e,2*e+1].ravel()])
    return f[2*R].sum()/b,f[2*U+1].sum()/a,np.array(S)
A1,A2=solve(.001,0),solve(0,.001); M=np.array([[A1[0],A2[0]],[A1[1],A2[1]]])
for k in(0,.2,.5,1):
    c=np.linalg.solve(M,[1,k]); S=c[0]*A1[2]+c[1]*A2[2]; vm=np.sqrt(S[:,0]**2-S[:,0]*S[:,1]+S[:,1]**2+3*S[:,2]**2); print('축/원주',k,'최고 배수',round(vm.max(),2))
c=np.linalg.solve(M,[1,0]); ex=c[0]*.001/a; print('유효 탄성비',round(1/ex/Em,3),'열린 비율',round(math.pi*d*d/4/(p*p*math.sqrt(3)/2),3),'요소',len(E))
