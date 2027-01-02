"""CalculiX 가 메모리를 넘을 때 쓰는 직접 만든 2차 사면체 선형 정적 풀이 (MKL PARDISO). 재료·하중은 부르는 쪽."""
import numpy as np,scipy.sparse as sp,pypardiso
G=np.array([[.58541020,.13819660,.13819660],[.13819660,.58541020,.13819660],[.13819660,.13819660,.58541020],[.13819660,.13819660,.13819660]])
def dN(l):  # gmsh 마디 순서: 4 꼭짓점, 01,12,20,03,23,13  ; l=(x,y,z), L0=1-x-y-z
    x,y,z=l;w=1-x-y-z
    return np.array([[1-4*w,4*x-1,0,0,4*(w-x),4*y,-4*y,-4*z,0,4*z],[1-4*w,0,4*y-1,0,-4*x,4*x,4*(w-y),-4*z,4*z,0],[1-4*w,0,0,4*z-1,-4*x,0,-4*y,4*(w-z),4*y,4*x]])
def Dm(E,nu):
    a=E/((1+nu)*(1-2*nu)); D=np.zeros((6,6)); D[:3,:3]=nu*a; D[[0,1,2],[0,1,2]]=(1-nu)*a; D[[3,4,5],[3,4,5]]=E/(2*(1+nu)); return D
def grad(X,E,l):
    d=dN(l); J=np.einsum('ij,ejk->eik',d,X[E]); det=np.linalg.det(J); g=np.einsum('eij,jk->eik',np.linalg.inv(J),d); return g,det
def Bm(g):
    n=len(g); B=np.zeros((n,6,30)); B[:,0,0::3]=g[:,0];B[:,1,1::3]=g[:,1];B[:,2,2::3]=g[:,2];B[:,3,0::3]=g[:,1];B[:,3,1::3]=g[:,0];B[:,4,1::3]=g[:,2];B[:,4,2::3]=g[:,1];B[:,5,0::3]=g[:,2];B[:,5,2::3]=g[:,0]; return B
def assemble(X,E,D,ch=20000):
    """D: (6,6) 또는 요소별 (ne,6,6). 위 삼각만"""
    n=3*len(X); K=sp.csr_matrix((n,n)); iu=np.triu_indices(30)
    for s in range(0,len(E),ch):
        e=E[s:s+ch]; De=D if D.ndim==2 else D[s:s+ch]; k=0
        for l in G:
            g,det=grad(X,e,l); B=Bm(g); k=k+np.einsum('eji,ejk,e->eik',B,(D@B) if D.ndim==2 else np.einsum('eij,ejk->eik',De,B),np.abs(det)/24,optimize=True)
        dof=(3*e[:,:,None]+np.arange(3)).reshape(len(e),30); I,J=dof[:,iu[0]].ravel(),dof[:,iu[1]].ravel(); v=k[:,iu[0],iu[1]].ravel()
        a,b=np.minimum(I,J),np.maximum(I,J); K=K+sp.coo_matrix((v,(a,b)),(n,n)).tocsr()
    return K
def stress(X,E,D,u):
    """마디 평균 응력 (nn,6) : xx yy zz xy yz zx"""
    S=np.zeros((len(X),6)); c=np.zeros(len(X)); cor=[(0,0,0),(1,0,0),(0,1,0),(0,0,1)]; U=u.reshape(-1,3)[E].reshape(len(E),30)
    for j,l in enumerate(cor):
        g,_=grad(X,E,l); e=np.einsum('eij,ej->ei',Bm(g),U); s=e@D if D.ndim==2 else np.einsum('eij,ej->ei',D,e); np.add.at(S,E[:,j],s); np.add.at(c,E[:,j],1)
    c[c==0]=1; return S/c[:,None]
def vm(s): return np.sqrt(.5*((s[...,0]-s[...,1])**2+(s[...,1]-s[...,2])**2+(s[...,2]-s[...,0])**2)+3*(s[...,3]**2+s[...,4]**2+s[...,5]**2))
def body(X,E,f):
    """f(x) -> (n,3) 부피력 -> 마디 힘"""
    F=np.zeros((len(X),3))
    for l in G:
        x,y,z=l;w=1-x-y-z; N=np.array([w*(2*w-1),x*(2*x-1),y*(2*y-1),z*(2*z-1),4*w*x,4*x*y,4*y*w,4*w*z,4*y*z,4*x*z]); _,det=grad(X,E,l); p=np.einsum('j,ejk->ek',N,X[E]); q=f(p)*(np.abs(det)/24)[:,None]
        for j in range(10): np.add.at(F,E[:,j],N[j]*q)
    return F
def solve(K,F,fix):
    """K 위 삼각, fix 는 0 으로 묶는 자유도"""
    n=K.shape[0]; keep=np.ones(n); keep[fix]=0; P=sp.diags(keep); K=(P@K@P+sp.diags(1-keep)).tocsr(); K.sort_indices(); F=np.asarray(F)*keep[:,None]
    s=pypardiso.PyPardisoSolver(mtype=2); s.set_iparm(1,1); s.set_iparm(2,3) ; s.factorize(K); u=s.solve(K,F); s.free_memory(everything=True); return u
