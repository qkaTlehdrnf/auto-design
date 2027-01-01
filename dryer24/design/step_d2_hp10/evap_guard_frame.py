import numpy as np,itertools,math
from scipy.sparse import coo_matrix;from scipy.sparse.linalg import splu
# 살창 뼈대 해석 (3차원 보). x 가로, z 세로, y 깊이
def run(slot,bw,nc,ct,cd,E,depth=5.,W=254.2,H=148.,fr=12.,sc=(28,226),verbose=1):
    p=slot+bw; n=int((W-4+bw)//p); win=n*slot+(n-1)*bw; side=(W-win)/2
    xs=[side/2]+[side+slot+bw/2+k*p for k in range(n-1)]+[W-side/2]
    zc=[H*(k+1)/(nc+1) for k in range(nc)]
    xs2=sorted(set([round(v,3) for v in xs]+list(sc)))
    zz=sorted(set([-fr/2,H+fr/2]+[round(H*k/((nc+1)*2),4) for k in range(0,(nc+1)*2+1)]))
    id={};nd=[]
    def N(x,z):
        k=(round(x,3),round(z,4))
        if k not in id:id[k]=len(nd);nd.append(k)
        return id[k]
    el=[]
    for x in xs:
        w=bw if xs[0]<x<xs[-1] else side
        for a,b in zip(zz,zz[1:]): el.append((N(x,a),N(x,b),w,depth,'v'))
    for z in (-fr/2,H+fr/2):
        for a,b in zip(xs2,xs2[1:]): el.append((N(a,z),N(b,z),fr,depth,'h'))
    for z in zc:
        for a,b in zip(xs,xs[1:]): el.append((N(a,z),N(b,z),ct,cd,'h'))
    G=E/2.7; I=[];J=[];V=[]
    for a,b,w,d,t in el:
        L=math.dist(nd[a],nd[b]);A=w*d;Iy_out=w*d**3/12;I_in=d*w**3/12
        s,l=min(w,d),max(w,d);Jt=l*s**3*(1/3-.21*s/l)
        # 국부 e1 축, e2=면안 옆, e3=y
        k=np.zeros((12,12))
        def add(ix,m):
            for i in range(len(ix)):
                for j in range(len(ix)):k[ix[i],ix[j]]+=m[i][j]
        add((0,6),E*A/L*np.array([[1,-1],[-1,1]]));add((3,9),G*Jt/L*np.array([[1,-1],[-1,1]]))
        def B(EI,sg):
            c=EI/L**3;q=sg*L
            return c*np.array([[12,6*q,-12,6*q],[6*q,4*L*L,-6*q,2*L*L],[-12,-6*q,12,-6*q],[6*q,2*L*L,-6*q,4*L*L]])
        add((1,5,7,11),B(E*I_in,1));add((2,4,8,10),B(E*Iy_out,-1))
        e1=np.array([1,0,0.]) if t=='h' else np.array([0,0,1.]);e3=np.array([0,1.,0]);e2=np.cross(e3,e1)
        R=np.array([e1,e2,e3]);T=np.kron(np.eye(4),R);K=T.T@k@T
        dof=[6*a+i for i in range(6)]+[6*b+i for i in range(6)]
        for i in range(12):
            for j in range(12):
                if K[i,j]:I.append(dof[i]);J.append(dof[j]);V.append(K[i,j])
    M=6*len(nd);K=coo_matrix((V,(I,J)),(M,M)).tocsc()
    fix=[id[(round(x,3),round(z,4))] for x in sc for z in(-fr/2,H+fr/2)];fd={6*i+j for i in fix for j in range(6)}
    fre=np.array([i for i in range(M) if i not in fd]);lu=splu(K[fre][:,fre])
    def sol(F):
        u=np.zeros(M);u[fre]=lu.solve(F[fre]);return u
    mid=min(range(len(zz)),key=lambda k:abs(zz[k]-(H/2)));zs=[z for z in zz if 0<z<H]
    # 50 N, Ø30: 가운데와 옆 가장자리
    out={}
    for nm,x0 in(('가운데',W/2),('옆끝',18)):
        F=np.zeros(M);sel=[k for k,(x,z) in enumerate(nd) if (x-x0)**2+(z-H/2)**2<=15.5**2]
        for k in sel:F[6*k+1]=50/len(sel)
        out['50N '+nm]=round(max(abs(sol(F)[1::6])),2)
    # Ø5.6 둥근 봉 20 N: 살 사이 벌어짐 평형 (마찰 0)
    zspan=[z for z in zs if all(abs(z-c)>1 for c in zc)];z0=min(zspan,key=lambda z:abs(z-H/2));i=len(xs)//2
    a,b=N(xs[i],z0),N(xs[i+1],z0);F=np.zeros(M);F[6*a]=-1;F[6*b]=1;u=sol(F);c=u[6*b]-u[6*a]
    for tol in(0,.2,.4):
        w=slot+tol;ok=False
        for _ in range(400):
            if w>=5.59:break
            w2=slot+tol+c*10*math.tan(math.asin(w/5.6))
            if abs(w2-w)<1e-4:ok=True;break
            w=w2
        out[f'봉 5.6, 틈+{tol}']=('막음 %.2f'%w) if ok else '뚫림'
    op=n*slot*(H-nc*ct)/(win*H)
    if verbose:print(f'틈{slot} 살{bw} 가로{nc}x{ct}x{cd} E{E}: 열린 {op*100:.1f}% (바깥 폭 기준 {op*win/W*100:.1f}%)',out)
    return n,side,win
if __name__=='__main__':
    for a in((4.8,1.8,5,1.0,3,4500),(4.8,1.8,6,1.0,3,4500),(4.6,1.6,6,1.0,3,4500),(4.6,1.6,7,.9,3,4500),(4.6,1.6,6,1.0,3,2000),(4.4,1.5,6,1.0,3,4500)): run(*a)
