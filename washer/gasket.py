"""문 고무 혀의 축대칭 유한요소 (작은 변형, EPDM E 2.4 MPa 로 가정): 유리가 5.2 mm 벌릴 때 누르는 힘, 물 압력 때, 접힘에 고이는 물. build.py 를 읽지 않게 단면을 직접 가져옴"""
import gmsh,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,re,json,math,os
H0=os.path.dirname(os.path.abspath(__file__)); src=open(H0+'/build.py').read()
tip=-5.2; P=eval(re.search(r'    g=(\[\(188,14\.6\).*\])',src).group(1)); E,nu=2.4,.47
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); G=gmsh.model.geo
pt=[G.addPoint(r,y,0,.5) for r,y in P]; ln=[G.addLine(pt[i],pt[(i+1)%len(pt)]) for i in range(len(pt))]
G.addPlaneSurface([G.addCurveLoop(ln)]); G.synchronize(); gmsh.option.setNumber('Mesh.ElementOrder',2); gmsh.model.mesh.generate(2)
t,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3)[:,:2]; ix={a:i for i,a in enumerate(t)}
T=np.array([ix[a] for a in gmsh.model.mesh.getElementsByType(9)[1]]).reshape(-1,6)
edge=lambda k:np.array([ix[a] for a in gmsh.model.mesh.getElementsByType(8,ln[k])[1]]).reshape(-1,3)
c=E/(1+nu)/(1-2*nu); C=c*np.array([[1-nu,nu,nu,0],[nu,1-nu,nu,0],[nu,nu,1-nu,0],[0,0,0,(1-2*nu)/2]])
I,J,V=[],[],[]
for e in T:
    x=X[e]; K=np.zeros((12,12))
    for a,b in((1/6,1/6),(2/3,1/6),(1/6,2/3)):   # 줄인 적분 (거의 안 줄어드는 고무)
        l=1-a-b; N=np.array([l*(2*l-1),a*(2*a-1),b*(2*b-1),4*l*a,4*a*b,4*b*l])
        d=np.array([[1-4*l,4*a-1,0,4*(l-a),4*b,-4*b],[1-4*l,0,4*b-1,-4*a,4*a,4*(l-b)]])
        Jm=d@x; D=np.linalg.solve(Jm,d); r=N@x[:,0]; B=np.zeros((4,12)); B[0,::2]=D[0]; B[1,1::2]=D[1]; B[2,::2]=N/r; B[3,::2]=D[1]; B[3,1::2]=D[0]
        K+=B.T@C@B*r*abs(np.linalg.det(Jm))/6*2*math.pi
    q=np.ravel(np.column_stack((2*e,2*e+1))); I+=list(np.repeat(q,12)); J+=list(np.tile(q,12)); V+=list(K.ravel())
n=2*len(X); K=sp.csr_matrix((V,(I,J)),(n,n)); iP=lambda r,y:min(range(len(P)),key=lambda i:math.hypot(P[i][0]-r,P[i][1]-y))
fx=set()   # 앞판 입술과 수조 목에 문 자리
for i,(r,y) in enumerate(X):
    if (r>=183.9 and y<=16.6) or y>67.9: fx|={2*i,2*i+1}
kt=iP(146.73+tip,31); tipn=np.unique(edge(kt)); w=math.atan2(.3,1); nr,ny=math.cos(w),math.sin(w)   # 유리 법선
def run(press,p):
    F=np.zeros(n)
    if p:   # 물 쪽: 혀 뒤에서 수조 목까지 (단면 목록의 차례)
        for k in range(kt+1,iP(170,77)):
            for e in edge(k):
                a,b,m=X[e[0]],X[e[1]],X[e[2]]; t_=b-a; nn=np.array([t_[1],-t_[0]])   # 길이를 품은 법선
                s=-1 if orient>0 else 1
                for q_,wt in((e[0],1/6),(e[1],1/6),(e[2],4/6)): F[2*q_:2*q_+2]+=s*p*nn*wt*2*math.pi*X[q_][0]
    pen=1e4; KK=K.tolil(); act=[i for i in tipn]
    for i in act:
        for A,a in((2*i,nr),(2*i+1,ny)):
            F[A]+=pen*a*press*nr
            for Bq,b in((2*i,nr),(2*i+1,ny)): KK[A,Bq]+=pen*a*b
    fr=np.array([i for i in range(n) if i not in fx]); KK=KK.tocsr(); u=np.zeros(n); u[fr]=sl.spsolve(KK[fr][:,fr],F[fr])
    f=sum(pen*(press*nr-(u[2*i]*nr+u[2*i+1]*ny)) for i in act); return f,u
orient=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
L=2*math.pi*146.3; wd=math.hypot(.9,3); o={'절점':len(X)}
for nm,pr,p in(('5.2 눌림',5.2,0),('3.2 눌림 (문이 2 mm 어긋난 쪽)',3.2,0),('5.2 + 물 5.0 kPa',5.2,.005),('3.2 + 물 5.0 kPa',3.2,.005)):
    f,u=run(pr,p)
    k0=iP(167,16.6); sf=np.unique(edge(k0)); Yd=X[sf]+u.reshape(-1,2)[sf]; gl=lambda q:((q[:,0]-146.73)+(q[:,1]-31)*.3)/math.hypot(1,.3); dg=gl(Yd); od=np.argsort(Yd[:,1])[::-1]; dd=dg[od]
    o.setdefault('입술 앞면에서 유리까지 mm (끝에서 뿌리로)',{})[nm]=[round(float(v),2) for v in dd[::max(1,len(dd)//8)]]
    o[nm]=dict(유리를_미는_힘_N=round(f,1),닿음_압력_kPa=round(f/L/wd*1000,1),앞으로_미는_몫_N=round(f*(math.sin(w)),1),가장_큰_움직임_mm=round(float(np.hypot(u[::2],u[1::2]).max()),2))
# 고이는 물: 가장 아래, 수조 목 안쪽 170 을 넘으면 수조로 흐름
V=0
for y in np.arange(22.75,77,.5):
    b=max([P[i][0]+(y-P[i][1])*(P[i+1][0]-P[i][0])/(P[i+1][1]-P[i][1]) for i in range(iP(170.2,22.4),iP(170,77)) if P[i][1]<=y<=P[i+1][1] and P[i][1]!=P[i+1][1]] or [170])
    if b>170: V+=(b*b*math.acos(170/b)-170*math.sqrt(b*b-170*170))*.5
o['아래 접힘에 남는 물 mL']=round(V/1000,1); o['금형: 가장 좁은 목 지름 (혀 끝, 눌리기 전)']=2*(145.83+tip); o['금형: 안쪽 코어 가장 큰 지름']=2*182.3; o['빼낼 때 늘어남 %']=round((182.3/(145.83+tip)-1)*100)
# 흔들림·내려앉음: 고무는 앞판 (y 21) 에서 수조 목 (y 68) 까지 길이에 비례해 따라간다고 보고, 실제 자세 (회전 포함) 에서 앞추 표면까지의 틈
src2=open(H0+'/build.py').read(); Q=P[iP(179.5,65):iP(173,21.3)+1]; pts=[]
for a,b in zip(Q,Q[1:]):
    m=max(2,int(math.dist(a,b)/.7)); pts+=[(a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m) for k in range(m+1)]
pts=np.array(pts); th=np.radians(np.arange(0,360,3)); c0=np.array([300.,0,440.])
GP=np.array([[r*math.cos(t),y,r*math.sin(t)] for t in th for r,y in pts])+c0; fr_=np.clip((GP[:,1]-21)/47,0,1)[:,None]
def cwgap(q,deg):   # 앞추 자리 (추 좌표) 까지: 앞면 y30, 둥근 비움 217 (y<37.5), 원뿔 208 (y<41.5) -> 192.5 (50) -> 191 (60), 위 비스듬한 비움
    on=(np.abs((deg+180)%360-180)<=83)|((deg%360>=97)&(deg%360<=263)); A=[(217,30.),(217,37.5)]+[(None,y) for y in np.arange(37.5,82,.5)]
    best=np.full(len(q),99.)
    for r,y in A:
        if r is None:
            r=np.full(len(q),float(np.interp(y,[22,41.5,50,60],[208,208,192.5,191]))); dz=max(0,26-22.5*(y-37)/27) if y<=64 else 0; t=np.radians(deg)
            rr=dz*np.sin(t)+np.sqrt(np.maximum(185.5**2-(dz*np.cos(t))**2,0)); r=np.where((y<=64),np.maximum(r,rr),r)
        d=np.hypot(r-np.hypot(q[:,0]-300,q[:,2]-440),q[:,1]-y); ins=(q[:,1]>=y)&(q[:,1]<y+.5)&(np.hypot(q[:,0]-300,q[:,2]-440)>r); best=np.minimum(best,np.where(ins,-d,d))
    return np.where(on,best,99)
def rig(P0,D):
    A=P0-P0.mean(0); B=P0+D; c=B.mean(0); U,_,Vt=np.linalg.svd(A.T@(B-c)); R=Vt.T@np.diag([1,1,np.linalg.det(Vt.T@U.T)])@U.T; return R,c-R@P0.mean(0)
def swing(fn,sc,step=1):
    Q_=json.load(open(H0+'/cad/'+fn)); P0=np.array(Q_['pts']); w=(99,);need=0; mouth=np.array([[300+170*math.cos(t),68,440+170*math.sin(t)] for t in th])
    for nm,tm,D in Q_['poses'][::step]:
        R,t=rig(P0,np.array(D)*sc); disp=(GP@R.T+t)-GP; g=GP+fr_*disp; q=(g-t)@R; deg=np.degrees(np.arctan2(q[:,2]-440,q[:,0]-300)); d=cwgap(q,deg); k=int(d.argmin())
        if d[k]<w[0]: w=(round(float(d[k]),1),nm,round(float(tm)),[round(float(v)) for v in GP[k]],round(float(deg[k])%360))
        m=mouth@R.T+t; f0=mouth*[1,0,1]+[0,23,0]; need=max(need,float(np.linalg.norm(m-f0,axis=1).max())-45)
    return w,round(need,1)
for lab,fn,sc in (('흔들림 x1.2','poses.json',1.2),('물이 가득 찬 고장','poses_full.json',1.)):
    w,need=swing(fn,sc); o[lab]={'앞추와 가장 좁은 틈 mm':w,'필요한 길이 여유 mm':need}
ms=lambda p:sum(math.dist(a,b) for a,b in zip(p,p[1:])); o['고무 길이 여유 (펴진 길이 - 곧은 45) mm']=round(ms([(171.6,21.9),(183.35,24.6),(183.35,31.2),(170.9,39.9),(170.9,47.8),(180.4,56.5),(180.4,61.5),(174,66),(174,68)])-math.dist((171.6,23),(174,68)),1)
# 수조가 34 mm 옆으로 갈 때 유리 자리의 혀가 얼마나 끌리나: 한 바퀴에 한 번 바뀌는 (n=1) 작은 변형 해석, 혀 끝은 자유
I,J,V=[],[],[]; C6=np.zeros((6,6)); C6[:3,:3]=c*(np.eye(3)*(1-2*nu)+nu); C6[3:,3:]=np.eye(3)*c*(1-2*nu)/2
for e in T:
    x=X[e]; Ke=np.zeros((18,18))
    for a,b in((1/6,1/6),(2/3,1/6),(1/6,2/3)):
        l=1-a-b; N=np.array([l*(2*l-1),a*(2*a-1),b*(2*b-1),4*l*a,4*a*b,4*b*l]); d=np.array([[1-4*l,4*a-1,0,4*(l-a),4*b,-4*b],[1-4*l,0,4*b-1,-4*a,4*a,4*(l-b)]])
        Jm=d@x; D=np.linalg.solve(Jm,d); r=N@x[:,0]; B=np.zeros((6,18))   # ur cos, uy cos, ut sin
        B[0,::3]=D[0]; B[1,1::3]=D[1]; B[2,::3]=N/r; B[2,2::3]=N/r; B[3,::3]=D[1]; B[3,1::3]=D[0]; B[4,::3]=-N/r; B[4,2::3]=D[0]-N/r; B[5,1::3]=-N/r; B[5,2::3]=D[1]
        Ke+=B.T@C6@B*r*abs(np.linalg.det(Jm))/6*math.pi
    q=np.ravel(np.column_stack((3*e,3*e+1,3*e+2))); I+=list(np.repeat(q,18)); J+=list(np.tile(q,18)); V+=list(Ke.ravel())
m3=3*len(X); K3=sp.csr_matrix((V,(I,J)),(m3,m3)); u=np.zeros(m3); fx3=[]
for i,(r,y) in enumerate(X):
    if r>=183.9 and y<=16.6: fx3+=[3*i,3*i+1,3*i+2]
    elif y>67.9: fx3+=[3*i,3*i+1,3*i+2]; u[3*i],u[3*i+2]=34.,-34.
fr=np.setdiff1d(np.arange(m3),fx3); u[fr]=sl.spsolve(K3[fr][:,fr],-(K3@u)[fr]); mv=u[3*tipn]*nr+u[3*tipn+1]*ny; R1=K3@u
o['물이 가득 차 34 mm 내려앉을 때']={'혀 끝이 유리에서 뜨는 쪽으로 끌리는 양 mm':round(float(np.abs(mv).max()),2),'남는 눌림 (5.2 에서) mm':round(5.2-float(np.abs(mv).max()),2),'수조를 되미는 힘 N':round(float(sum(R1[3*i]-R1[3*i+2] for i,(r,y) in enumerate(X) if y>67.9)))}
gmsh.finalize(); json.dump(o,open(H0+'/gasket.json','w'),ensure_ascii=False,indent=1); print(json.dumps(o,ensure_ascii=False,indent=1))
