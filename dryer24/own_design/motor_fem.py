"""2차원 비선형 자기장 유한요소 해석 (자석 모터, 9홈 6극 집중권). 압축기 모터와 드럼·송풍기 공용 모터.
gmsh 메시 + 뉴턴법. 출력: 역기전력, 평균 토크, 맥동, 동손·철손 어림. 추정 계산이며 측정 아님."""
import math, json, sys, os, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.interpolate import PchipInterpolator as PI
mu0=4e-7*math.pi
_B=np.array([0,.3,.5,.7,.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.0,2.2,2.5]); _H=np.array([0,42,60,75,95,110,130,165,235,400,850,2000,4000,7500,13500,23000,120000,358000.])   # 0.5 mm 무방향성 강판 (M400-50A 급 대표값)
_h=PI(_B,_H); _dh=_h.derivative()
def nu_fe(b):
    b=np.clip(b,1e-4,2.5); h=_h(b); return h/b, _dh(b)      # nu, dH/dB
def mesh(M,th,fine):
    import gmsh; gmsh.initialize(interruptible=False); gmsh.option.setNumber('General.Terminal',0); g=gmsh.model.occ
    Ro,Rb,Rr,Rs=M['Ro'],M['Rb'],M['Rr'],M['Rsh']; z=[]
    disk=lambda r:(2,g.addDisk(0,0,0,r,r))
    yoke=g.cut([disk(Ro)],[disk(Ro-M['yoke'])])[0]; teeth=[]
    for k in range(9):
        t=g.addRectangle(Rb+.0003,-M['tw']/2,0,Ro-M['yoke']+.001-Rb-.0003,M['tw']); g.rotate([(2,t)],0,0,0,0,0,1,k*2*math.pi/9); teeth.append((2,t))
    ring=g.cut([disk(Rb+M['tip'])],[disk(Rb)])[0]; sl_=[]
    for k in range(9):
        t=g.addRectangle(0,-M['so']/2,0,Ro*.9,M['so']); g.rotate([(2,t)],0,0,0,0,0,1,(k+.5)*2*math.pi/9); sl_.append((2,t))
    shoe=g.cut(ring,sl_)[0]; st=g.fuse(yoke,teeth+shoe)[0]
    out=disk(Ro); rot=disk(Rr); mid1=disk(Rr+(Rb-Rr)/3); mid2=disk(Rr+(Rb-Rr)*2/3); sh=disk(Rs); mag=[]
    if M['type']=='ipm':
        for k in range(6):
            a=k*math.pi/3+th; t=g.addRectangle(M['mr'],-M['mw']/2,0,M['mt'],M['mw']); b=g.addRectangle(M['mr']-.0,-M['mw']/2-M['bar'],0,M['mt'],M['mw']+2*M['bar'])
            g.rotate([(2,t),(2,b)],0,0,0,0,0,1,a); mag+=[(2,t),(2,b)]
    else: mag=[disk(Rr-M['mt'])]
    lines=[]
    for k in range(9):
        a=(k+.5)*2*math.pi/9; p=g.addPoint((Rb+M['tip'])*math.cos(a),(Rb+M['tip'])*math.sin(a),0); q=g.addPoint((Ro-M['yoke'])*math.cos(a),(Ro-M['yoke'])*math.sin(a),0); lines.append((1,g.addLine(p,q)))
    if M['type']=='spm':
        for k in range(6):
            a=(k+.5)*math.pi/3+th; p=g.addPoint((Rr-M['mt'])*math.cos(a),(Rr-M['mt'])*math.sin(a),0); q=g.addPoint(Rr*math.cos(a),Rr*math.sin(a),0); lines.append((1,g.addLine(p,q)))
    g.fragment([out],st+[rot,mid1,mid2,sh]+mag+lines); g.synchronize()
    f=gmsh.model.mesh.field; f.add('MathEval',1); gp=(Rb-Rr); f.setString(1,'F',f'{gp/3/fine}+0.10*Abs(Sqrt(x*x+y*y)-{(Rb+Rr)/2})/{fine}'); f.setAsBackgroundMesh(1)
    for o in('Mesh.MeshSizeExtendFromBoundary','Mesh.MeshSizeFromPoints'): gmsh.option.setNumber(o,0)
    gmsh.option.setNumber('Mesh.MeshSizeMax',.0022/fine); gmsh.model.mesh.generate(2)
    tg,xy,_=gmsh.model.mesh.getNodes(); _,_,en=gmsh.model.mesh.getElements(2); mp=np.zeros(int(tg.max())+1,int); mp[tg.astype(int)]=np.arange(len(tg)); T=mp[en[0].astype(int)].reshape(-1,3); X=xy.reshape(-1,3)[:,:2]; gmsh.finalize()
    u=np.unique(T); mp=-np.ones(len(X),int); mp[u]=np.arange(len(u)); return X[u],mp[T]
def region(M,c,th):
    r=np.hypot(c[:,0],c[:,1]); a=np.arctan2(c[:,1],c[:,0]); n=len(r); R=np.zeros(n,int); coil=np.zeros(n); Mx=np.zeros((n,2))   # 0 공기 1 철 2 자석 3 구리
    Rb,Rr=M['Rb'],M['Rr']; tk=np.round(a/(2*math.pi/9)).astype(int); da=a-tk*2*math.pi/9; y=r*np.sin(da); st=r>Rb
    iron=st&((r>M['Ro']-M['yoke'])|(np.abs(y)<M['tw']/2)|((r<Rb+M['tip'])&(np.pi/9*r-np.abs(da)*r>M['so']/2*1.0))); R[iron]=1
    cu=st&~iron&(r>Rb+M['tip']); R[cu]=3; coil[cu]=((tk[cu]%9)+1)*np.sign(y[cu])
    ro=r<Rr; b=a-th; pk=np.round(b/(math.pi/3)).astype(int); db=b-pk*math.pi/3; xl=r*np.cos(db); yl=r*np.sin(db); sg=np.where(pk%2==0,1.,-1.); R[ro]=1
    if M['type']=='ipm':
        s=ro&(xl>M['mr'])&(xl<M['mr']+M['mt']); m=s&(np.abs(yl)<M['mw']/2); bar=s&~m&(np.abs(yl)<M['mw']/2+M['bar']); R[m]=2; R[bar]=0; ang=pk*math.pi/3+th
        Mx[m]=np.c_[np.cos(ang),np.sin(ang)][m]*sg[m,None]
    else:
        m=ro&(r>Rr-M['mt']); R[m]=2; Mx[m]=np.c_[np.cos(a),np.sin(a)][m]*sg[m,None]
    return R,coil,Mx
SEQ=[0,1,2]*3      # 이빨 k 의 상 (9홈 6극: U V W 반복)
def solve(M,th,I3,fine=1.):
    """I3: 상별 암페어턴 (이빨 하나)"""
    X,T=mesh(M,th,fine); P=X[T]; b=P[:,[1,2,0],1]-P[:,[2,0,1],1]; c=P[:,[2,0,1],0]-P[:,[1,2,0],0]; A=.5*(b[:,0]*c[:,1]-b[:,1]*c[:,0]); s=np.sign(A); A=np.abs(A); b=b*s[:,None]/(2*A)[:,None]; c=c*s[:,None]/(2*A)[:,None]
    cen=P.mean(1); R,coil,Mg=region(M,cen,th); n=len(X); J=np.zeros(len(T)); S={}
    for k in range(9):
        for sg in(1,-1):
            q=coil==sg*(k+1); S[k,sg]=A[q].sum(); J[q]=sg*I3[SEQ[k]]/S[k,sg]
    Hc=M['Br']/(mu0*1.05); F=np.zeros(n); np.add.at(F,T,(J*A/3)[:,None]*np.ones(3)); np.add.at(F,T,(Hc*A)[:,None]*(Mg[:,:1]*c-Mg[:,1:]*b)*1.0)
    bd=np.hypot(*X.T)>M['Ro']*(1-1e-6); fr=np.where(~bd)[0]; a=np.zeros(n); fe=R==1; ii=np.repeat(T,3,1).ravel(); jj=np.tile(T,(1,3)).ravel()
    nu=np.full(len(T),1/mu0); nu[R==2]/=1.05
    G=b[:,:,None]*b[:,None,:]+c[:,:,None]*c[:,None,:]
    for it in range(40):
        gx=(a[T]*b).sum(1); gy=(a[T]*c).sum(1); B=np.hypot(gx,gy); nf,dH=nu_fe(B); nu[fe]=nf[fe]; dn=np.zeros(len(T)); q=fe&(B>1e-3); dn[q]=(dH[q]-nf[q])/B[q]**2
        v=gx[:,None]*b+gy[:,None]*c; Ke=(nu*A)[:,None,None]*G; Kt=Ke+(dn*A)[:,None,None]*v[:,:,None]*v[:,None,:]
        rh=F.copy(); np.add.at(rh,T,-(nu*A)[:,None]*v); Km=sp.csr_matrix((Kt.ravel(),(ii,jj)),(n,n))[fr][:,fr]; d=np.zeros(n); d[fr]=sl.spsolve(Km.tocsc(),rh[fr]); 
        lam=1. if it>3 else .7; a+=lam*d
        if np.abs(d).max()<1e-6*max(np.abs(a).max(),1e-9): break
    gx=(a[T]*b).sum(1); gy=(a[T]*c).sum(1); Bx,By=gy,-gx; B=np.hypot(Bx,By); r=np.hypot(*cen.T); gm=(r>M['Rr'])&(r<M['Rb'])&(R==0); r1,r2=M['Rr'],M['Rb']
    ct,sn=cen[:,0]/r,cen[:,1]/r; Br=Bx*ct+By*sn; Bt=-Bx*sn+By*ct; Tq=(r*Br*Bt*A)[gm].sum()/(mu0*(r2-r1))*M['L']
    psi=np.zeros(3); aa=a[T].mean(1)
    for k in range(9): psi[SEQ[k]]+=((aa*A)[coil==k+1].sum()/S[k,1]-(aa*A)[coil==-k-1].sum()/S[k,-1])*M['L']     # 1턴 쇄교 자속 (상당 이빨 3개 합)
    stf=(R==1)&(r>M['Rb']); return dict(T=Tq,psi=psi,B=B,A=A,X=X,tri=T,R=R,Bst=np.sqrt((B[stf]**2*A[stf]).sum()/A[stf].sum()),Bmax=np.percentile(B[stf],99.5),Afe=A[stf].sum(),Acu=np.mean([S[k,1] for k in range(9)]),Amag=A[R==2].sum(),Arfe=A[(R==1)&(r<M['Rr'])].sum(),n=n,it=it,a=a)
def _j(z): 
    r=solve(*z); return {k:v for k,v in r.items() if k in('T','psi','Bst','Bmax','Afe','Acu','Amag','Arfe','n','it')}
def evaluate(M,torque,rpm,pool,npos=6,fine=1.,fill=.42,Ke=None,Tw=100.,wire='Cu'):
    """같은 토크를 내는 전류를 찾아 효율을 냄. 자석 축 기준 q 축 전류"""
    pp=3; dth=2*math.pi/pp/6/npos; pos=[i*dth for i in range(npos)]
    oc=pool.map(_j,[(M,t,(0,0,0),fine) for t in pos]); 
    # 상 자속을 60도 창 + 3상 대칭으로 한 주기 1차 성분
    E=np.array([ (o['psi']@np.exp(-1j*2*math.pi/3*np.array([0,1,2])*1))*2/3*np.exp(-1j*0) for o in oc]); ph=np.unwrap(np.angle(E)); 
    s=1 if (ph[-1]-ph[0])>0 else -1; psi1=np.abs(E).mean(); phi0=np.mean(ph-s*pp*np.array(pos))
    def cur(AT,t,adv=0): 
        d=phi0+s*pp*t; return tuple(AT*math.cos(d+s*(math.pi/2+adv)-0*k+2*math.pi/3*k*1) for k in range(3))
    AT=torque/(1.5*pp*psi1)
    ld=pool.map(_j,[(M,t,cur(AT,t),fine) for t in pos]); Tm=np.mean([o['T'] for o in ld]); 
    if abs(Tm)<1e-9: raise RuntimeError
    AT2=AT*torque/abs(Tm); ld=pool.map(_j,[(M,t,cur(AT2,t),fine) for t in pos]); Ts=np.abs([o['T'] for o in ld]); Tm=Ts.mean(); AT2*=torque/Tm
    o=ld[0]; Scu=o['Acu']*fill*.5*2/1.0    # 이빨 하나 코일 한 변 구리 단면 (홈 반쪽 x 점적률)
    Scu=o['Acu']*fill; lt=2*(M['L']+.006)+2*(M['tw']+.004)+math.pi*.004; r20,dw=dict(Cu=(1.72e-8,8940),Al=(2.80e-8,2700))[wire]; rho=r20*(1+.00393*(Tw-20))
    Pcu=9*(AT2/math.sqrt(2))**2*rho*lt/Scu; f=pp*rpm/60; mfe=o['Afe']*M['L']*7650; Pfe=1.8*(2.6*(f/50)**1.35)*np.mean([q['Bst'] for q in ld])**2*mfe*1.0
    Pm=torque*rpm*2*math.pi/60; mcu=9*lt*Scu*dw
    Kel=pp*(2*math.pi*1000/60)*psi1*math.sqrt(3)/math.sqrt(2)     # 1턴당 선간 V/krpm
    N=round(Ke/Kel) if Ke else 1
    return dict(psi1=psi1,AT=AT2,Tm=Tm,ripple=(Ts.max()-Ts.min())/Tm,Pcu=Pcu,Pfe=Pfe,Pout=Pm,eff=Pm/(Pm+Pcu+Pfe),mfe=mfe,m_lam=(math.pi*M['Ro']**2)*1.0*M['L']*7650,mcu=mcu,mmag=o['Amag']*M['L']*M['rhom'],mrot=o['Arfe']*M['L']*7650,Bst=o['Bst'],Bmax=o['Bmax'],J=AT2/math.sqrt(2)/Scu/1e6,N=N,Ke=N*Kel,Irms=AT2/math.sqrt(2)/N,Rll=2*3*N*N*rho/(1+.00393*(Tw-25))*lt/Scu,wire=math.sqrt(4*Scu/N/math.pi)*1e3,nodes=o['n'],L=M['L']*1e3)
