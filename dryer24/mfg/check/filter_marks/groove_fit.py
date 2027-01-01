"""앞 혀 고리 꼬리가 홈 벽을 미는 힘: 꼬리 반쪽 (평면 변형 사각 요소, B-bar) + 홈 두 벽은 외팔보. 선형, 마찰 없음, 모서리 빠짐"""
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,sys
def tail(rows,ov,EM=5.,nu=.47,slot=1.6,t=.7,y0=15.,y1=21.,gap=.1,nx=12,ny=240):
    ys=np.linspace(y0,y1,ny+1)
    def prof(y):
        h=t
        for c in rows:
            u=y-c
            if -.6<u<=0: h=max(h,t+(gap+ov)*(1+u/.6))
            elif 0<u<.4: h=max(h,t+(gap+ov)*(1-u/.4))
        return h
    hs=np.array([prof(y) for y in ys]); X=np.array([[hs[j]*i/nx for i in range(nx+1)] for j in range(ny+1)]); Y=np.repeat(ys[:,None],nx+1,1)
    nid=lambda j,i:j*(nx+1)+i; lam=EM*nu/((1+nu)*(1-2*nu));G=EM/2/(1+nu)
    I,J_,V=[],[],[];g=1/3**.5;ND=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    for j in range(ny):
        for i in range(nx):
            n=[nid(j,i),nid(j,i+1),nid(j+1,i+1),nid(j+1,i)];P=np.array([[X.flat[a],Y.flat[a]] for a in n]);Bs=[];vol=0;Bm=0
            for a,b in ND*g:
                dN=np.array([[s*(1+b*q)/4,q*(1+a*s)/4] for s,q in ND]);Jc=dN.T@P;dj=np.linalg.det(Jc);d=dN@np.linalg.inv(Jc).T
                Bs.append((d,dj));vol+=dj;Bm=Bm+d.ravel()*dj
            Bm=Bm/vol;k=np.zeros((8,8))
            for d,dj in Bs:
                B=np.zeros((4,8));B[0,0::2]=d[:,0];B[1,1::2]=d[:,1];B[3,0::2]=d[:,1];B[3,1::2]=d[:,0]
                B[:3]-=(B[0]+B[1])/3
                B[3]*=1;D=np.diag([2*G,2*G,2*G,G]);k+=B.T@D@B*dj
            k+=(lam+2*G/3)*np.outer(Bm,Bm)*vol
            dof=[q for a in n for q in(2*a,2*a+1)]
            for p in range(8):
                for q in range(8): I.append(dof[p]);J_.append(dof[q]);V.append(k[p,q])
    nd=2*(nx+1)*(ny+1);K=sp.csr_matrix((V,(I,J_)),(nd,nd))
    def press(half):     # 벽이 가운데에서 half
        act=set(np.where(hs>half)[0]);
        for it in range(60):
            fix={2*nid(j,0):0. for j in range(ny+1)};fix[2*nid(0,0)+1]=0.
            for j in act: fix[2*nid(j,nx)]=half-hs[j]
            f=np.array(sorted(fix));u=np.zeros(nd);u[f]=[fix[a] for a in f];fr=np.setdiff1d(np.arange(nd),f)
            if not act: return np.zeros(ny+1)
            u[fr]=sl.spsolve(K[fr][:,fr].tocsc(),-(K[fr]@u));R=K@u;r=np.array([R[2*nid(j,nx)] if j in act else 0. for j in range(ny+1)])
            bad={j for j in act if r[j]>1e-9};new={j for j in range(ny+1) if j not in act and hs[j]+u[2*nid(j,nx)]>half+1e-7}
            if not bad and not new: break
            act=(act-bad)|new
        return -r
    return ys,press
def wall(ys,N,tw,y,E=2200.,yb=22.5):      # N 각 마디 힘/mm; y 에서 밀림
    EI=E*tw**3/12/(1-.35**2);a=yb-ys;s=yb-y
    return sum(n*(s*s*(3*b-s) if s<b else b*b*(3*s-b))/6/EI for n,b in zip(N,a) if n)
if __name__=='__main__':
    mu=.5
    for nm,rows,ov,tw in(('지금 세 줄 0.25, 바깥 살 1.0',(16.6,18.2,19.8),.25,1.),('세 줄 0.10',(16.6,18.2,19.8),.10,1.),('깊은 두 줄 0.10',(18.6,20.2),.10,1.),('깊은 두 줄 0.15',(18.6,20.2),.15,1.),('깊은 두 줄 0.05',(18.6,20.2),.05,1.),('깊은 두 줄 0.15, 살 1.2',(18.6,20.2),.15,1.2)):
        ys,pr=tail(rows,ov);op=0.
        for it in range(14):
            N=pr(.8+op/2);f=[wall(ys,N,q,ys[len(ys)*3//10]) for q in(tw,1.2)];op+=.45*(sum(f)-op)
        M=sum(N*(22.5-ys));print(nm,f'미는 힘 {N.sum():.2f} N/mm (벽이 굳으면 {pr(.8).sum():.2f}), 바깥 살 끝 벌어짐 {wall(ys,N,tw,15.):.2f}, 뿌리 {6*M/tw**2:.0f} MPa, 꽂거나 뽑는 힘 {2*mu*N.sum():.2f} N/mm',flush=True)
