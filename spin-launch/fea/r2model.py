"""r2 썰매(geo='r2': 실제 모서리 반지름, 2 mm 절연층, 가운데 압축 블록): 단면(x,z>=0)을 2D 사각 2차 요소로 나눠 Y로 압출(C3D20R/C3D15). mm, N, MPa, t.
bay: 리브 반피치 구간. full: 8 m 전체(상하 대칭). 도체는 레일 쪽 앞판과 바깥 옆판에만 닿고 나머지 면은 1 mm 틈."""
import gmsh, numpy as np, json, sys, subprocess, os, time
W='/home/user/w/fea2/'; HERE=os.path.dirname(os.path.abspath(__file__))
P=dict(mode='bay',tf=8.,tb=4.,ti=6.,fw=20.,tw=4.,ts=4.,tr=8.,pitch=180.,h=9.,hy=(2,4),x_in=-430.,over=530.,cap=30.,gus=70.,t4=7.,tc=6.,I=1.67e6,Mv=5.,pmax=3475.,g=4410e3,yshift=-1440.,brake=0,end=20.,ra=25.,ycut=-3350.,grade=0.,nu=8,Fend=1.9e6,nthr=2,geo='r2',rf=16.,lf=3.,Ef=2e4,Ei=5e3)
FIL=[[(-705,100),(-685,120),(-685,121),(-705,121)],[(-705,680),(-695,690),(-705,690)],[(-705,610),(-705,599),(-695,599),(-695,600)],[(-625,690),(-615,680),(-614,680),(-614,690)]]
def infil(x,z):
    for q in FIL:
        a=np.array(q,float); b=np.roll(a,-1,0); c=(b[:,0]-a[:,0])*(z-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0])
        if (c>-1e-9).all() or (c<1e-9).all(): return True
    return False
R=405.; RT,RC,RG=4.43e-9,8.0e-9,1.9e-9
def section(p):
    """영역: 이름 -> 다각형/호. 반환 pts,quads/tri 2차, 이름"""
    tf,tb,ti,tw,ts=(p[k] for k in('tf','tb','ti','tw','ts')); xb=-614.; X1=xb+tb; top=690+p['t4']; h=p['h']
    gmsh.initialize(); gmsh.option.setNumber('General.Verbosity',1); g=gmsh.model.occ
    def poly(q):
        pt=[g.addPoint(a,b,0) for a,b in q]; l=[g.addLine(pt[i],pt[(i+1)%len(pt)]) for i in range(len(pt))]; return g.addPlaneSurface([g.addCurveLoop(l)])
    box=lambda x0,x1,z0,z1: poly([(x0,z0),(x1,z0),(x1,z1),(x0,z1)])
    S={}
    S['front']=box(-705-tf,-705,0,top); S['back']=box(xb,X1,0,top)
    S['fill']=box(-705,-630 if p['geo']=='r2' else -615,p['tc'],30)
    for n,z in(('w2',121),('w3',599-tw),('w4',690)): S[n]=box(-705,xb,z,z+(p['t4'] if z==690 else tw))
    if p['geo']=='r2':
        rf=p['rf']; 
        def loop(seq):   # (x,z) 또는 (x,z,cx,cz)=이전 점에서 중심 c의 호로 도착
            pt=[g.addPoint(q[0],q[1],0) for q in seq]; l=[]
            for i in range(len(seq)):
                j=(i+1)%len(seq); q=seq[j]
                l.append(g.addCircleArc(pt[i],g.addPoint(q[2],q[3],0),pt[j]) if len(q)==4 else g.addLine(pt[i],pt[j]))
            return g.addPlaneSurface([g.addCurveLoop(l)])
        c=-705+rf; d=xb-rf; ri=rf-2
        S['C1']=loop([(-703,30),(-616,30),(-616,119),(c,119),(-703,121-rf,c,121-rf)])
        S['i1']=box(-705,-703,30,121-rf)
        S['C2']=loop([(-703,599+rf),(c,601,c,599+rf),(-616,601),(-616,690-rf),(d,688,d,690-rf),(-693,688),(-703,678,-693,678)])
        S['i2']=loop([(-705,599+rf),(-703,599+rf),(-703,678),(-693,688,-693,678),(d,688),(d,690),(-693,690),(-705,678,-693,678)])
        S['kA']=loop([(-705,121-rf),(-705,121),(c,121),(-705,121-rf,c,121-rf)][:3]+[]) if 0 else loop([(-705,121),(c,121),(-705,121-rf,c,121-rf)])
        S['kB']=loop([(-705,599),(-705,599+rf),(c,599,c,599+rf)])
        S['kC']=loop([(-705,690),(-705,678),(-693,690,-693,678)])
        tc=p['tc']; S['kE']=loop([(xb,tc),(xb-14,tc),(xb,tc+14,xb-14,tc+14)])
        S['kD']=loop([(xb,690),(d,690),(xb,690-rf,d,690-rf)])
    else: S['C1']=box(-705,-615,30,120); S['C2']=box(-705,-615,600,690)
    S['CX']=box(-705,-615,121+tw,599-tw)       # 끝 돌림 구간(양 끝에서만 도체)
    a1,a2=121+tw,599-tw; q=p['gus']      # 코일 사이 빈칸의 격판(리브 위치에만)
    S['g1']=poly([(-705,a1),(xb,a1),(xb,a1+q+30),(xb-15,a1+q),(-660,a1+q*.7),(-690,a1+q),(-705,a1+q)]); S['g2']=poly([(-705,a2),(xb,a2),(xb,a2-q-30),(xb-15,a2-q),(-660,a2-q*.7),(-690,a2-q),(-705,a2-q)])
    for k,q_ in enumerate(FIL if p['geo']!='r2' else []): S['f%d'%k]=poly(q_)      # 도체 모서리 반지름 10 mm 자리의 Ti 살(45도로 근사)
    S['w1']=box(-705,xb,0,p['tc'])
    # 띠: +X 반원 + 곧은 다리
    a=[g.addPoint(*q,0) for q in((R,0),(R+ts,0),(0,R+ts),(X1,R+ts),(X1,R),(0,R))]; o=g.addPoint(0,0,0)
    S['strap']=g.addPlaneSurface([g.addCurveLoop([g.addLine(a[0],a[1]),g.addCircleArc(a[1],o,a[2]),g.addLine(a[2],a[3]),g.addLine(a[3],a[4]),g.addLine(a[4],a[5]),g.addCircleArc(a[5],o,a[0])])])
    rr=R+ts+p['ra']; b=[g.addPoint(*q,0) for q in((R+ts,0),(rr,0),(0,rr),(-90,rr-10),(-90,R+ts),(0,R+ts))]
    S['ribR']=g.addPlaneSurface([g.addCurveLoop([g.addLine(b[0],b[1]),g.addCircleArc(b[1],o,b[2]),g.addLine(b[2],b[3]),g.addLine(b[3],b[4]),g.addLine(b[4],b[5]),g.addCircleArc(b[5],o,b[0])])])
    xi=p['x_in']; S['inner']=box(xi,xi+ti,0,330)
    S['ribA']=poly([(X1,0),(xi,0),(xi,330),(-310,382),(-150,R),(X1,R)])
    S['ribB']=poly([(X1,R+ts),(-90,R+ts),(-90,rr-10),(-250,rr+5),(-p['over'],top),(X1,top)]); S['ribC']=poly([(-705-tf,top),(-p['over'],top),(-p['over']-25,top+p['cap']),(-705-tf,top+p['cap'])])
    names=list(S); g.fragment([(2,S[names[0]])],[(2,S[n]) for n in names[1:]]); g.synchronize()
    o_=gmsh.option.setNumber
    for k,v in dict(MeshSizeMax=h,MeshSizeMin=h*.5,MeshSizeFromCurvature=0,RecombineAll=1,RecombinationAlgorithm=1,Algorithm=8,ElementOrder=2,SecondOrderIncomplete=1).items(): o_('Mesh.'+k,v)
    if p['geo']=='r2':
        F_=gmsh.model.mesh.field; ids=[]
        for x,z,rr_,sz in ((-697,112,22,p['lf']),(-697,607,22,2*p['lf']),(-698,683,18,2*p['lf']),(-619,p['tc']+5,16,p['lf']),(-621,683,18,2*p['lf'])):
            i=F_.add('Ball'); F_.setNumber(i,'XCenter',x); F_.setNumber(i,'YCenter',z); F_.setNumber(i,'Radius',rr_); F_.setNumber(i,'Thickness',50); F_.setNumber(i,'VIn',sz); F_.setNumber(i,'VOut',h); ids.append(i)
        i=F_.add('Min'); F_.setNumbers(i,'FieldsList',ids); F_.setAsBackgroundMesh(i); o_('Mesh.MeshSizeMin',p['lf']*.6); o_('Mesh.MeshSizeExtendFromBoundary',0)
    gmsh.model.mesh.generate(2); t,x,_=gmsh.model.mesh.getNodes(); N=x.reshape(-1,3)[:,:2]; pos=np.zeros(int(t.max())+1,int); pos[t.astype(int)]=np.arange(len(t))
    E=[]
    et,_,en=gmsh.model.mesh.getElements(2)
    for k,e in zip(et,en): E+=[pos[q.astype(int)] for q in e.reshape(-1,{16:8,9:6}[k])]
    gmsh.finalize(); return N,E
def inpoly(x,z,p):
    tw,q=p['tw'],p['gus']; d=min(z-121-tw,599-tw-z)
    if d<0 or x>-614: return False
    top=np.interp(x,[-705,-690,-660,-629,-614],[q,q,q*.7,q,q+30]); return d<top
def coilzone(x,z,p):
    rf=p['rf']; xb=-614.
    if p['tc']<z<30:
        if x<-630: return 'fill'
        return 'plate' if x>xb-14 and z<p['tc']+14 and np.hypot(x-xb+14,z-p['tc']-14)>14 else 'void'
    def cor(cx,cz,sx,sz,r): # 모서리 상자 안이면 호 중심까지 거리, 아니면 None
        X0,Z0=cx+sx*r,cz+sz*r
        return np.hypot(x-X0,z-Z0) if (x-X0)*sx<0 and (z-Z0)*sz<0 else None
    for q in ((-705,121,1,-1),(-705,599,1,1),(xb,690,-1,-1)):
        d=cor(*q,rf)
        if d is not None and ((q[1]==121 and 30<z<121) or (q[1]==599 and 599<z<690) or (q[1]==690 and 600<z<690)):
            return 'plate' if d>rf else ('void' if q[1]==690 else 'ins') if d>rf-2 else ('C1' if z<300 else 'C2')   # 레일 쪽 모서리는 절연층이 닿아 하중을 받음
    d=cor(-705,690,1,-1,12.)
    if d is not None and 600<z<690: return 'plate' if d>12 else 'ins' if d>10 else 'C2'
    if 30<z<121:
        if x>-616 or z>119: return 'void'
        return 'ins' if x<-703 else 'C1'
    if 599<z<690:
        if x>-616 or z<601: return 'void'
        return 'ins' if x<-703 or z>688 else 'C2'
def region(c,p):
    x,z=c
    if p['geo']=='r2' and -705<x<-614:
        q=coilzone(x,z,p)
        if q: return q
    tf,tb,ti,tw,ts=(p[k] for k in('tf','tb','ti','tw','ts')); xb=-614.; r=np.hypot(x,z)
    if z>690+p['t4']: return 'rib'
    if x<-705: return 'plate'
    if x<xb:
        if z<p['tc']: return 'plate'
        if z<30: return 'fill' if x<-615 else 'void'
        if infil(x,z): return 'plate'
        for a in(121,599-tw,690):
            if a<z<a+(p['t4'] if a==690 else tw): return 'plate'
        if x<-615 and (30<z<120 or 600<z<690): return 'C1' if z<200 else 'C2'
        if x<xb and inpoly(x,z,p): return 'G'
        return 'CX' if 121+tw<z<599-tw and x<-615 else 'void'
    if x<xb+tb: return 'plate'
    if (x>0 and R-1<r<R+ts) or (x<=0 and R<z<R+ts): return 'strap'
    if p['x_in']<x<p['x_in']+ti and z<330: return 'FL'
    return 'rib'
def build(p):
    N,E=section(p); cen=np.array([N[e[:4 if len(e)==8 else 3]].mean(0) for e in E]); reg=[region(c,p) for c in cen]
    # CX 옆 1 mm 띠: 빈 곳
    tr,pi=p['tr'],p['pitch']; nr,nf=p['hy']
    if p['mode']=='bay': fw=p['fw']; sl=[(tr/2/nr,True)]*nr+[(fw,False)]+[((pi-tr)/2-fw)/(nf-1)*1. and (((pi-tr)/2-fw)/(nf-1),False)]*(nf-1); y0=0.; tag=['mid']*len(sl); fl=[q<nr+1 for q in range(len(sl))]
    else:
        fw=p['fw']; n=int(round((8000-2*90-2*p['end'])/pi)); pi=(8000-2*90-2*p['end'])/n; y0=-4000.
        sl=[(p['end'],True),(90.,False)]; tag=['endp','turn']
        for i in range(n):
            sl+=[(tr,True),(fw,False),(pi-tr-2*fw,False),(fw,False)]; tag+=['mid']*4
        sl+=[(tr,True),(90.-tr,False),(p['end'],True)]; tag+=['mid','turn','endp']
    if p['mode']!='bay':
        fl=[q[1] or abs(q[0]-fw)<1e-6 for q in sl]
    ys=np.r_[y0,y0+np.cumsum([s[0] for s in sl])]
    n2=len(N); iscor=np.zeros(n2,bool)
    for e in E: iscor[e[:4 if len(e)==8 else 3]]=True
    nid=lambda k,half,i: (2*k+half)*n2+i
    el={'hex':[],'wed':[]}; mt={'hex':[],'wed':[]}; ed=[]
    for k,(s,rib) in enumerate(sl):
        for j,(e,r) in enumerate(zip(E,reg)):
            if p['geo']=='r2' and tag[k]=='turn' and -703<cen[j][0]<-616 and 30<cen[j][1]<688 and r not in('C1','C2'): r='CX'   # 끝 돌림: 도체가 끊기지 않고 이어지고 격벽은 그 앞에서 끝남
            m=r
            if r=='void': 
                if not(tag[k]=='endp' and cen[j][0]<-600): continue
                m='plate'
            if r=='strap' and p['mode']!='bay' and (ys[k]+ys[k+1])/2<p['ycut']:
                if cen[j][0]>-90: continue
            if r=='rib' and p['mode']!='bay' and cen[j][0]>-90 and np.hypot(*cen[j])>R and (ys[k]+ys[k+1])/2<p['ycut']: continue
            if r=='rib' and not rib: continue
            if r=='FL':        # 리브 안쪽 모서리 플랜지(리브마다 폭 tr+2fw)
                if not fl[k]: continue
                r=m='rib'; 
            elif False: pass
            if r=='G':
                r='CX' if tag[k] in('turn','endp') else 'rib'
                if r=='rib' and not rib: continue
                if r=='rib': m='rib'
            if r=='CX':
                if tag[k]=='turn': m='C3'
                elif tag[k]=='endp': m='plate'
                else: continue
            if tag[k]=='endp' and r in('C1','C2','fill','ins'): m='plate'
            if tag[k]=='endp' and (r=='rib' or r=='strap'): 
                if r=='rib' : m='rib'
            nc=4 if len(e)==8 else 3; c=e[:nc]; q=e[nc:]
            P2=N[c]; ar=np.sum(P2[:,0]*np.roll(P2[:,1],-1)-np.roll(P2[:,0],-1)*P2[:,1])
            if ar>0: c=c[::-1]; q=q[::-1]; q=np.r_[q[1:],q[:1]]        # +y 법선이 되도록 뒤집음 (모서리 i=c[i]-c[i+1])
            a=np.r_[nid(k,0,c),nid(k+1,0,c),nid(k,0,q),nid(k+1,0,q),nid(k,1,c)]; key='hex' if nc==4 else 'wed'
            el[key].append(a); mt[key].append((m,k)); 
            if r=='strap' and m=='strap' and cen[j][0]>0:
                for i in range(nc):
                    u,v=N[c[i]],N[c[(i+1)%nc]]
                    if abs(np.hypot(*u)-R)<.01 and abs(np.hypot(*v)-R)<.01: ed.append((key,len(el[key])-1,3+i,k,(u[0]+v[0])/2/np.hypot(*(u+v)/1)*2))
    X=np.zeros(((2*len(sl)+1)*n2,3))
    for k in range(len(sl)+1):
        X[2*k*n2:(2*k+1)*n2]=np.c_[N[:,0],np.full(n2,ys[k]),N[:,1]]
        if k<len(sl): X[(2*k+1)*n2:(2*k+2)*n2]=np.c_[N[:,0],np.full(n2,(ys[k]+ys[k+1])/2),N[:,1]]
    H=np.array(el['hex']).reshape(-1,20); Q=np.array(el['wed'],int).reshape(-1,15)
    used=np.unique(np.r_[H.ravel(),Q.ravel()]); mp=np.zeros(len(X),int); mp[used]=np.arange(len(used))
    return X[used],mp[H],mp[Q],mt,ed,ys
def vol_of(X,H,Q):
    def quadpr(c): # 모서리 절점으로 부피
        a,b=c[:,:c.shape[1]//2],c[:,c.shape[1]//2:]; n=a.shape[1]; x,z=a[...,0],a[...,2]
        return .5*abs((x*np.roll(z,-1,1)-np.roll(x,-1,1)*z).sum(1))*(b[:,0,1]-a[:,0,1])
    return np.r_[quadpr(X[H[:,:8]]),quadpr(X[Q[:,:6]])]
def qveh(y):
    """발사체 선하중 t/m -> 요람 접촉 구간. y는 발사체 좌표 mm. 합 5 t, 무게중심 -1.44 m"""
    return np.where((y>-4700)&(y<700),4255/5400.,np.where((y>=700)&(y<1700),501/1000.,np.where((y>=1700)&(y<2400),244/700.,0.)))*1e-3   # t/mm
def solve(p,tag):
    t0=time.time(); X,H,Q,mt,ed,ys=build(p); nh=len(H); lay=np.array([m[1] for m in mt['hex']+mt['wed']]); mat=np.array([m[0] for m in mt['hex']+mt['wed']]); V=vol_of(X,H,Q)
    cen=np.r_[X[H[:,:8]].mean(1),X[Q[:,:6]].mean(1)]; ym=(ys[1:]+ys[:-1])/2
    rho={'C1':RC,'C2':RC,'C3':RC,'fill':RG,'ins':RG}; r_=np.array([(RT if m=='fill' and p['Ef']>9e4 else rho.get(m,RT)) for m in mat]); mass=r_*V
    LL=json.load(open(HERE+'/leg_loads_r2.json')); I=[q['I'] for q in LL]; f=lambda i,k: np.interp(p['I'],I,[q['legs'][i][k] for q in LL])/1e3   # N/mm
    F={'C2':(f(0,2),f(0,3)),'C1':(f(1,2),f(1,3))}; g=p['g']; br=p['brake']*9806.65
    Ltot=ys[-1]-ys[0]; full=p['mode']!='bay'; veh=0 if br else 1
    pr=(qveh(ym+p['yshift'])*g/(2*R) if full else np.full(len(ym),p['pmax']/(2*R)))*veh
    Fv=sum(pr[k]*R*(ys[k+1]-ys[k]) for k in range(len(ym))); gx=g if veh else 0.
    legL=V[(mat=='C1')].sum()/8100.; tot=Fv+mass.sum()*gx; s=tot/(-(F['C1'][0]+F['C2'][0])*legL) if veh else 0.
    # 모멘트(전체 모델): 코일 힘 합력 위치와 관성 합력 위치 차이
    my=(sum(pr[k]*R*(ys[k+1]-ys[k])*ym[k] for k in range(len(ym)))+(mass*gx*cen[:,1]).sum())/max(tot,1)
    uf={}
    if full and veh and p['nu']>1:
        yb=np.linspace(-4000,4000,p['nu']+1); u=np.clip(np.searchsorted(yb,cen[:,1])-1,0,p['nu']-1); mat=mat.astype('U8')
        for q in range(p['nu']):
            i=(u==q)&np.isin(mat,['C1','C2']); d=(mass[u==q]*gx).sum()+sum(pr[k]*R*(ys[k+1]-ys[k]) for k in range(len(ym)) if yb[q]<=ym[k]<yb[q+1]); LL_=V[(u==q)&(mat=='C1')].sum()/8100.
            uf[q]=d/(-(F['C1'][0]+F['C2'][0])*LL_)
        zc=(yb[1:]+yb[:-1])/8000; sh=zc**2-(zc**2).mean()     # 처짐 상쇄용 전류 배분: 양 끝 단위를 조금 세게
        for q in range(p['nu']): uf[q]+=p['grade']*sh[q]/abs(sh).max()
        base=mat.copy()
        for q in range(p['nu']):
            for c_ in('C1','C2'): m_=(u==q)&(base==c_); mat[m_]=c_+'u%d'%q; F[c_+'u%d'%q]=F[c_]; rho[c_+'u%d'%q]=RC
    acs=[]
    for m in np.unique(mat):
        a=[gx,br,0.]
        s_=uf[int(m[-1])] if 'u' in m and uf else s
        if m in F: a[0]+=F[m][0]*s_/8100./RC if veh else 0.; a[2]+=F[m][1]*(s_ if veh else .15)/8100./RC
        acs.append((m,a))
    # 제동: 코일에 -Y 전단력. 관성(+Y)과 평형
    if br:
        mc=mass[np.isin(mat,['C1','C2'])].sum()
        for m,a in acs:
            if m in F: a[1]-=mass.sum()*br/mc
    job=W+tag; E1=nh+len(Q)
    with open(job+'.inp','w') as o:
        o.write('*NODE,NSET=NALL\n'); np.savetxt(o,np.c_[np.arange(1,len(X)+1),X],fmt='%d,%.8g,%.8g,%.8g')
        for m in np.unique(mat):
            for ty,A,off in(('C3D20R',H,0),('C3D15',Q,nh)):
                i=np.where(mat[off:off+len(A)]==m)[0]
                if len(i):
                    o.write(f'*ELEMENT,TYPE={ty},ELSET=E{m}\n')
                    B=np.c_[i+off+1,A[i]+1]
                    if ty=='C3D20R': o.write('\n'.join(','.join(map(str,b[:12]))+',\n'+','.join(map(str,b[12:])) for b in B)+'\n')
                    else: np.savetxt(o,B,fmt='%d',delimiter=',')
        prop={'C1':(1e5,.3),'C2':(1e5,.3),'C3':(1e5,.3),'fill':(p['Ef'],.3),'ins':(p['Ei'],.3)}
        for m in np.unique(mat):
            e=prop.get(m[:2] if m[0]=='C' else m,(114000.,.34)); o.write(f'*MATERIAL,NAME=M{m}\n*ELASTIC\n{e[0]},{e[1]}\n*DENSITY\n{RT if m=='fill' and p['Ef']>9e4 else rho.get(m,RT)}\n*SOLID SECTION,ELSET=E{m},MATERIAL=M{m}\n')
        eps=.01; o.write('*BOUNDARY\n'); wr=lambda ns,d: o.write(''.join(f'{i+1},{d},{d}\n' for i in ns))
        wr(np.where(abs(X[:,2])<eps)[0],3)
        z0=np.where((abs(X[:,2])<eps)&(abs(X[:,0]+612)<3))[0]
        if not full: z0=np.array([np.argmin(np.hypot(X[:,0]+660,X[:,2]-75)+abs(X[:,1]-ys[0]))])   # 불평형 잔차(약 1%)는 도체 한 점에서 받아 Ti 응력에 영향 없게
        if not full: wr(np.where((abs(X[:,1]-ys[0])<eps)|(abs(X[:,1]-ys[-1])<eps))[0],2); fx=z0[[0]]
        else:
            q=z0[np.argsort(X[z0,1])]; fx=q[[np.argmin(abs(X[q,1]+3000)),np.argmin(abs(X[q,1]-3000))]]; wr([q[np.argmin(abs(X[q,1]))]],2)
        wr(fx,1); 
        o.write('*STEP\n'+('*BUCKLE\n4\n' if p.get('buckle') else '*STATIC,SOLVER=SPOOLES\n')+'*DLOAD\n')
        for m,a in acs:
            n=np.linalg.norm(a)
            if n>0: o.write(f'E{m},GRAV,{n:.9g},{a[0]/n:.9g},{a[1]/n:.9g},{a[2]/n:.9g}\n')
        mg=p['ts']*RT*gx     # 띠 자체 관성까지 넣은 접촉 압력 분포(막 평형)
        for key,i,fc,k,ct in ed:
            if pr[k]>0: o.write(f'{i+1+(nh if key=="wed" else 0)},P{fc},{pr[k]+mg*.5708+mg*(1-2*ct):.6g}\n')
        if full:   # 끝 돌림을 밖으로 미는 자기력(에너지/길이 추정): C3와 만나는 끝판 안쪽 대신 C3 체적력으로
            c3=mat=='C3'
            if c3.any():
                m3=mass[c3].sum()/2; sc=1. if veh else .15
                for sg,nm in((-1,'E3A'),(1,'E3B')):
                    i=np.where(c3&(np.sign(cen[:,1])==sg))[0]; 
                    # 요소면 압력 대신 등가 절점력
                    A=[H[j] if j<nh else Q[j-nh] for j in i]; w=np.zeros(len(X))
                    for j,a in zip(i,A): w[a]+=V[j]/len(a)
                    w*=p['Fend']*sc*sg/w.sum(); nz=np.where(w)[0]; o.write('*CLOAD\n'+''.join(f'{n+1},2,{w[n]:.6g}\n' for n in nz))
        o.write('*NODE FILE\nU\n*NODE PRINT,NSET=NALL,TOTALS=ONLY\nRF\n'+''.join(f'*EL PRINT,ELSET=E{m}\nS\n' for m in np.unique(mat))+'*END STEP\n')
    print(tag,'nodes',len(X),'el',E1,'s',round(s,3),flush=True)
    env=dict(os.environ,OMP_NUM_THREADS=str(p['nthr']),CCX_NPROC_EQUATION_SOLVER=str(p['nthr']))
    r=subprocess.run(['timeout','1500','ccx',job],cwd=W,env=env,capture_output=True,text=True)
    if r.returncode or 'ERROR' in r.stdout: print(r.stdout[-1200:],r.stderr[-300:]); raise SystemExit(1)
    if p.get('buckle'): t=open(job+'.dat').read().split('BUCKLING')[0] if 'BUCKLING' not in open(job+'.dat').read()[:400] else open(job+'.dat').read()[:900]; print(t[:900]); return
    pk=np.zeros(E1); sm=np.zeros((E1,6)); cn=np.zeros(E1)
    for blk in open(job+'.dat').read().split('stresses')[1:]:
        a=np.array([l.split() for l in blk.split('\n')[2:] if len(l.split())==8],float)
        if not len(a): continue
        i=a[:,0].astype(int)-1; S=a[:,2:]; vm=lambda S:np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-S[:,2])**2+(S[:,2]-S[:,0])**2)+3*(S[:,3:]**2).sum(1))
        np.maximum.at(pk,i,vm(S)); np.add.at(sm,i,S); np.add.at(cn,i,1)
    sm/=np.maximum(cn,1)[:,None]; net=vm(sm)
    U=np.zeros_like(X); on=False
    for l in open(job+'.frd'):
        if l.startswith(' -4'): on=l.split()[1]=='DISP'
        elif l.startswith(' -1') and on: U[int(l[3:13])-1]=[float(l[13+12*j:25+12*j]) for j in range(3)]
        elif l.startswith(' -3'): on=False
    rf=[l for l in open(job+'.dat').read().split('total force')[1].split('\n')[1:4] if l.strip()][0].split()
    q99=lambda v,m,q:(lambda i:float(v[m][i][np.searchsorted(np.cumsum(V[m][i]),q*V[m].sum())]))(np.argsort(v[m]))
    out=dict(tag=tag,p=p,nodes=len(X),elems=E1,mag_scale=s,unit_scale=uf,force_centre_offset_mm=float(my),RF=[float(q) for q in rf],umax=float(np.linalg.norm(U,axis=1).max()),sec=time.time()-t0)
    k=2e3/Ltot*1e3; ti=np.isin(mat,['plate','rib','strap'])
    out['kg_per_m']={m:float(mass[mat==m].sum()*k) for m in np.unique(mat)}; out['kg_total_if_full']=float(mass.sum()*2e3)
    for m in('plate','rib','strap'): z=mat==m; out[m]=dict(net999=q99(net,z,.999),netmax=float(net[z].max()),pk999=q99(pk,z,.999),pkmax=float(pk[z].max()),at=np.round(cen[np.where(z)[0][pk[z].argmax()]]).tolist(),netat=np.round(cen[np.where(z)[0][net[z].argmax()]]).tolist())
    z=np.char.startswith(mat,'C'); out['coil_net99']=q99(net,z,.99); out['coil_max']=float(pk[z].max())
    np.savez(W+tag+'.npz',X=X,H=H,Q=Q,mat=mat,net=net,pk=pk,U=U); json.dump(out,open(W+tag+'.json','w'),indent=1)
    for e in('.dat','.frd','.inp','.sta','.cvg','.12d'):
        if os.path.exists(job+e) and not p.get('keep'): os.remove(job+e)
    return out
if __name__=='__main__':
    p=dict(P); p.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {}); o=solve(p,sys.argv[2] if len(sys.argv)>2 else 'bay')
    for k,v in o.items():
        if k!='p': print(k,v)
