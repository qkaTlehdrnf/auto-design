"""r4 판: 뒤판(썰매 구간)에 간격 제어 장치 무게 mc[t]를 고르게 실음. 나머지는 r3/struct/warm_r1200.py와 같음.
r3 상온 요람 전체(8 m + 뒤쪽 스커트 받침) 3D 모델. 단면(x,z>=0) 2차 요소를 Y로 압출. 발사체 좌표계 단면, Y는 썰매 좌표.
하중: 발사체/스커트 접촉압(450 g), 자체 관성, 링크 힘(코일 단위 1 m별, 힘과 모멘트 평형). mm N MPa t."""
import gmsh,numpy as np,json,sys,os,subprocess,time
W=os.environ.get('W','/home/user/w5')+'/'
VEH=json.load(open(os.environ.get('VEHJ','veh_line.json')))   # r5: 발사체 해석에서 나온 받침 반력 분포 [발사체 좌표 y0, 180 mm 마다 kN]
P0=dict(h=24.,tb=5.,ts=3.3,ti=6.,tr=11.,ra=31.,pitch=180.,wl=40.,yoff=1600.,ext=1900.,rows=(124.2,100.6,61.8,85.2),g=4410e3,nthr=2,ff=25.,x_in=-430.,over=530.,cap=30.,zf=330.,bl=0.,mode='full',tl=6.,fex=2,td=5.,ydb=(-5000.,-1700.),zs=0.,nb=15.,ysp=(-5950.,-2350.),yfull=-4400.)
P=dict(P0,h=36.,tb=4.5,tr=10.,rows=(151.,94.5,58.5,98.6),td=4.,ydb=(-4700.,-1800.),g=3675e3,uni=1,slope=0.,trim=(0.,)*8,run=80.,contact=0.,zc=(75.,225.),beta=0.,sh=(),rk=0.)
ZT=800.; SX=(-520.,-430.,-340.,-250.,-160.,-70.); SA=(3.,15.5,28.,44.,59.,74.,87.); SH=20.; SW=3.   # 받침 팔 꼭대기, 띠 세로 보강살(곧은 부분 x, 둥근 부분 각도), 높이, 두께
R=405.; RT=4.43e-9; XB=-614.; ROW=((0,16),(117,133),(587,603),(686,698)); LUG=20.
def knee(xi,r):   # 안쪽 판과 경사변이 만나는 오목 모서리의 반지름(짧은 직선 6개로 근사)
    if r<=0: return [(xi,330)]
    xi+=5.; d=np.array([-310-xi+0.,382-330.]); d/=np.hypot(*d); a=np.arccos(d[1]); T=r*np.tan(a/2); c=np.array([xi+r,330-T])
    return [(xi-5.,330-T),]+[tuple(c+r*np.array([-np.cos(q),np.sin(q)])) for q in np.linspace(0,a,7)]
def section(p):
    g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',1); o=g.model.occ
    def loop(q):
        t=[o.addPoint(a[0],a[1],0) for a in q]; l=[]; c=o.addPoint(0,0,0)
        for i in range(len(q)):
            j=(i+1)%len(q); l.append(o.addCircleArc(t[i],c,t[j]) if len(q[j])>2 else o.addLine(t[i],t[j]))
        return o.addPlaneSurface([o.addCurveLoop(l)])
    X1=XB+p['tb']; ts=p['ts']; rr=R+ts+p['ra']; xi=p['x_in']; S=[]
    box=lambda a,b,c,d:loop([(a,c),(b,c),(b,d),(a,d)])
    S.append(box(XB,X1,0,698)); S.append(loop([(R,0),(R+ts,0),(0,R+ts,1),(X1,R+ts),(X1,R),(0,R),(R,0,1)][:-1]+[]) if 0 else None); S.pop()
    # 띠
    a=[o.addPoint(*q,0) for q in((R,0),(R+ts,0),(0,R+ts),(X1,R+ts),(X1,R),(0,R))]; c=o.addPoint(0,0,0)
    S.append(o.addPlaneSurface([o.addCurveLoop([o.addLine(a[0],a[1]),o.addCircleArc(a[1],c,a[2]),o.addLine(a[2],a[3]),o.addLine(a[3],a[4]),o.addLine(a[4],a[5]),o.addCircleArc(a[5],c,a[0])])]))
    b=[o.addPoint(*q,0) for q in((R+ts,0),(rr,0),(0,rr),(-90,rr-10),(-90,R+ts),(0,R+ts))]
    S.append(o.addPlaneSurface([o.addCurveLoop([o.addLine(b[0],b[1]),o.addCircleArc(b[1],c,b[2]),o.addLine(b[2],b[3]),o.addLine(b[3],b[4]),o.addLine(b[4],b[5]),o.addCircleArc(b[5],c,b[0])])]))
    S.append(box(xi,xi+p['ti'],0,p['zf'])); S.append(loop([(X1,0),(xi,0),*knee(xi,p['rk']),(-310,382),(-150,R),(X1,R)])); S.append(loop([(X1,R+ts),(-90,R+ts),(-90,rr-10),(-250,rr+5+p['nb']),(-p['over'],698),(X1,698)]))
    if p.get('pd',0)>0:   # 안쪽 멈춤 띠의 받침: 리브 끝을 Z 788까지 올리고 양쪽에 덧살 pd, 팔을 X -928까지
        xo=-p.get('padx',530.); S.append(loop([(XB,698),(-p['over'],698),(xo,ZT),(XB,ZT)])); S.append(loop([(X1,640),(-462.1,640),(-p['over'],698),(X1,698)])); S.append(box(-928,XB,761,ZT)); S.append(box(-928,XB,753,761)); S.append(box(XB,xo,753,761))   # 팔과 그 아래 8 mm 판(폭 130)
    else: S.append(loop([(XB,698),(-p['over'],698),(-p['over']-25,698+p['cap']),(XB,698+p['cap'])]))
    if p.get('bh',0)>0: S.append(box(X1,xi,117,117+p['bh']))   # 리브 사이를 잇는 세로 판
    if p.get('et',0)>0: S.append(box(-400,-325,518,518+p['et']))   # 리브 바깥 가장자리를 잇는 세로 판
    if p.get('st',0)>0:
        for x_ in SX: S.append(box(x_-SW/2,x_+SW/2,R+ts,R+ts+SH))
        for q_ in SA:
            u_=np.array([np.sin(np.radians(q_)),np.cos(np.radians(q_))]); w_=np.array([u_[1],-u_[0]])*SW/2; S.append(loop([tuple(u_*(R+ts-.3)-w_),tuple(u_*(R+ts-.3)+w_),tuple(u_*(R+ts+SH)+w_),tuple(u_*(R+ts+SH)-w_)]))
    if p['bl']>0: S.append(box(X1,X1+p['bl'],0,698)); S.append(box(X1,-90,R-p['bl'],R)); S.append(box(X1,-90,R+ts,R+ts+p['bl']))
    if p['td']>0:
        q=R+ts+p['td']; S.append(loop([(R+ts,0),(q,0),(0,q,1),(X1,q),(X1,R+ts),(0,R+ts)])) if 0 else None
        a=[o.addPoint(*w,0) for w in((R+ts,0),(q,0),(0,q),(X1,q),(X1,R+ts),(0,R+ts))]; S.append(o.addPlaneSurface([o.addCurveLoop([o.addLine(a[0],a[1]),o.addCircleArc(a[1],c,a[2]),o.addLine(a[2],a[3]),o.addLine(a[3],a[4]),o.addLine(a[4],a[5]),o.addCircleArc(a[5],c,a[0])])]))
    if p['zs']>0: S.append(box(R-20,R+ts+p['ra']+5,p['zs'],p['zs']+30))
    if p['run']>0:
        h0=rr-10-(R+ts+p['td']); L_=p['run']; r_=(L_*L_+h0*h0)/(2*h0); zz=R+ts+p['td']; a=[o.addPoint(*w,0) for w in((-90,zz),(-90,rr-10),(-90-L_,zz))]; cc=o.addPoint(-90-L_,zz+r_,0)
        S.append(o.addPlaneSurface([o.addCurveLoop([o.addLine(a[0],a[1]),o.addCircleArc(a[1],cc,a[2]),o.addLine(a[2],a[0])])]))
    for z0,z1 in ROW: S.append(box(XB-LUG,XB,z0,z1))
    keep=len(S)-len(ROW)-1 if p['zs']>0 else None
    o.fragment([(2,S[0])],[(2,s) for s in S[1:]]); o.synchronize()
    for k,v in dict(MeshSizeMax=p['h'],MeshSizeMin=p['h']*.35,RecombineAll=1,RecombinationAlgorithm=1,Algorithm=8,ElementOrder=2,SecondOrderIncomplete=1).items(): g.option.setNumber('Mesh.'+k,v)
    g.model.mesh.generate(2); t,x,_=g.model.mesh.getNodes(); N=x.reshape(-1,3)[:,:2]; pos=np.zeros(int(t.max())+1,int); pos[t.astype(int)]=np.arange(len(t)); E=[]
    et,_,en=g.model.mesh.getElements(2)
    for k,e in zip(et,en): E+=[pos[q.astype(int)] for q in e.reshape(-1,{16:8,9:6}[k])]
    g.finalize(); return N,E
def region(x,z,p):
    X1=XB+p['tb']; r=np.hypot(x,z); ts=p['ts']
    if p.get('et',0)>0 and -400<x<-325 and 518<z<518+p['et']: return 'et'
    if p.get('bh',0)>0 and X1<x<p['x_in'] and 117<z<117+p['bh']: return 'bh'
    if p.get('pd',0)>0:
        if x<XB and z>740: return 'arm' if z>761 else 'aplt'
        if 753<z<761: return 'bh'   # 팔의 판을 리브 끝까지 이은 것(길이 방향으로 이어짐)
        if z>640 and x>X1 or z>698: return 'pad'
    if p.get('st',0)>0:
        if x<0 and R+ts<z<R+ts+SH and min(abs(x-x_) for x_ in SX)<SW/2: return 'str'
        if x>0 and R+ts<r<R+ts+SH and min(abs(r*np.sin(np.arctan2(x,z)-np.radians(q_))) for q_ in SA)<SW/2: return 'str'
    if x<XB:
        return 'lug%d'%[i for i,(a,b) in enumerate(ROW) if a<z<b][0]
    if z>698: return 'cap'
    if x<X1: return 'back'
    if (x>0 and R-1<r<R+ts) or (x<=0 and R<z<R+ts): return 'strap'
    if p['td']>0 and ((x>0 and R+ts<r<R+ts+p['td']) or (x<=0 and R+ts<z<R+ts+p['td'])): return 'dbl'
    if x>300 and r>R+ts+p['ra']+.2 or x>300 and r<R-.5: return 'off'
    if x>300 and z<p['zs']: return 'spine'
    if p['x_in']<x<p['x_in']+p['ti'] and z<p['zf']: return 'FL'
    if p['bl']>0 and (x<X1+p['bl'] or (x<-90 and (R-p['bl']<z<R or R+ts<z<R+ts+p['bl']))): return 'bl'
    return 'rib' if x<-90 or r<R else 'ring'
ARC=np.radians(130.);KARC=2*np.sin(ARC)+ARC+np.sin(2*ARC)/2
def qveh(y):   # 발사체 좌표 mm -> t/mm. 반력 분포를 질량으로 환산(옆 가속 VEH['g'] 에서 구한 값)
    yb=np.array([v[0] for v in VEH['line']])+90.;q=np.array([v[1] for v in VEH['line']])*1e3/180./VEH['g'];return np.interp(y,yb,q,left=0.,right=0.)
def solve(p,tag):
    t0=time.time(); N,E=section(p); cen=np.array([N[e[:4 if len(e)==8 else 3]].mean(0) for e in E]); reg=[region(a,b,p) for a,b in cen]
    tr=p['tr']; pi=p['pitch']; fl=(p['wl']-tr)/2; bl=p['bl']; n=int(8000//pi); y=-4000.; sl=[]; m0=(8000-n*pi)/2
    # (두께, 종류) R=리브, F=링크 폭(러그, 플랜지), B=필렛 띠, N=일반
    def cell(ext):
        f=pi if not ext else pi*p['fex']; rest=(f-tr-2*fl)/2-(25 if p.get('pd',0)>0 and not ext else 0); k='X' if ext else ''
        pd=p.get('pd',0); a=([(25,'S')] if p.get('pd',0)>0 and not ext else [])+[(rest,'N'+k)]+([(fl-bl,'F'+k),(bl,'B'+k)] if bl>0 else [(fl-pd,'F'+k),(pd,'G'+k)] if pd>0 and not ext else [(fl,'F'+k)]); return a+[(tr,'R'+k)]+a[::-1]
    ne=int(round(p['ext']/(pi*p['fex']))) 
    if p['ext']>0:
        for _ in range(ne): sl+=cell(True)
        y=-4000-ne*pi*p['fex']
    if m0>1: sl.append((m0,'N'))
    for _ in range(n): sl+=cell(False)
    if m0>1: sl.append((m0,'N'))
    # 양 끝 마감 리브
    # 리브 사이 판을 Y로 더 잘게(ny 본체, nyx 뒤쪽 연장부). 국부 좌굴을 보려면 필요
    sl=[(w_/q_,t_) for w_,t_ in sl for q_ in [(p.get('nyx',1) if 'X' in t_ else p.get('ny',1)) if t_[0]=='N' else 1] for _ in range(q_)]
    te=p.get('te',tr); sl=[(tr,'R'+('X' if p['ext']>0 else ''))]+sl+[(te,'R')]; ys=np.r_[y-tr,y-tr+np.cumsum([s[0] for s in sl])]
    n2=len(N); nid=lambda k,h,i:(2*k+h)*n2+i; H=[];Q=[];mh=[];mq=[];ed=[]; ec=[];es=[]
    for k,(s,t) in enumerate(sl):
        X_='X' in t; T=t[0]
        for j,(e,r) in enumerate(zip(E,reg)):
            z=cen[j][1]
            yl_=(ys[k]+ys[k+1])/2
            if r=='off': continue
            if r=='dbl':
                if p['ydb'][0]<yl_<p['ydb'][1] or p.get('ydb2',(9e9,9e9))[0]<yl_<p.get('ydb2',(9e9,9e9))[1]: r='strap'
                else: r='rib' if cen[j][0]<-90 else 'ring'
            if r=='spine': r='rib0' if p['ysp'][0]<yl_<p['ysp'][1] else 'ring'
            if X_ and p['run']>0 and r=='rib' and T=='R' and z>R+p['ts']+p['td'] and cen[j][0]>-90-p['run']:
                h0=R+p['ts']+p['ra']-10-(R+p['ts']+p['td']); r_=(p['run']**2+h0*h0)/(2*h0)
                if np.hypot(cen[j][0]+90+p['run'],z-(R+p['ts']+p['td']+r_))>r_: r='ring'
            if X_ and (z>R+p['ts']+p['td'] and r not in('ring','rib0') and yl_<p['yfull'] or r.startswith('lug')): continue
            if r=='et':
                if T=='R': r='rib'
                elif abs(yl_)>4000: continue
            if r=='str':
                if T=='R': r='rib'
                elif X_: continue
            if r=='bh':
                if T=='R' and z<700: r='rib'
                elif T in 'RG' and z>700: r='pad' if abs(yl_)<=4000 else 'off'
                elif abs(yl_)>4000: continue
            if r=='off': continue
            if r=='aplt' and T=='S': continue   # 받침 판은 칸마다 끊음(길이 방향 굽힘을 받지 않게)
            if r=='pad':
                if abs(yl_)>4000: r='rib'
                if T not in 'RG' or z>698 and abs(yl_)>4000: continue
            if r=='arm' and (T not in 'RG' or abs(yl_)>4000) or r=='aplt' and abs(yl_)>n*pi/2: continue
            if r.startswith('lug') and T not in 'RFBG' : continue
            if r.startswith('lug') and (ys[k]<-4000 or k==len(sl)-1): continue
            if p.get('tp',0) and T=='G' and r in('rib','ring') and -200<cen[j][0]<-20 and z>R: r='tpad'
            if r in('rib','cap','ring') and T!='R': continue
            if r=='bl' and T not in 'RB': continue
            if r=='FL' and T in 'NS': continue
            m={'rib0':'ring','FL':'rib','cap':'rib','bl':'rib','back':'plate'}.get(r,r)
            nc=4 if len(e)==8 else 3; c=e[:nc]; q=e[nc:]; P2=N[c]; ar=np.sum(P2[:,0]*np.roll(P2[:,1],-1)-np.roll(P2[:,0],-1)*P2[:,1])
            if ar>0: c=c[::-1]; q=q[::-1]; q=np.r_[q[1:],q[:1]]
            a=np.r_[nid(k,0,c),nid(k+1,0,c),nid(k,0,q),nid(k+1,0,q),nid(k,1,c)]; (H if nc==4 else Q).append(a); (mh if nc==4 else mq).append((m,k))
            if m in('rib','pad') and T in 'RG' and p['contact']>0 and len(p['sh']) and -4000<=yl_<=4000:
                a0_=np.array([-250.,R+p['ts']+p['ra']+5+p['nb']]); d0_=np.array([-p['over'],698.])-a0_; d0_/=np.hypot(*d0_)
                for i in range(nc):
                    u,v=N[c[i]],N[c[(i+1)%nc]]
                    if all(abs((w_-a0_)[0]*d0_[1]-(w_-a0_)[1]*d0_[0])<.02 for w_ in(u,v)) and p['sh'][0]<(u[1]+v[1])/2<p['sh'][1]: ec.append((nc,(len(H) if nc==4 else len(Q))-1,i,abs(u[1]-v[1])*s,yl_))
            if m=='arm' and p['contact']<0:
                for i in range(nc):
                    u,v=N[c[i]],N[c[(i+1)%nc]]
                    if abs(u[0]+928)<.01 and abs(v[0]+928)<.01: ec.append((nc,(len(H) if nc==4 else len(Q))-1,i,abs(u[1]-v[1])*s,yl_))
            if m=='ring' and p['contact']>0 and not len(p['sh']) and -4000<=yl_<=4000:
                for i in range(nc):
                    u,v=N[c[i]],N[c[(i+1)%nc]]; ro=R+p['ts']+p['ra']
                    if abs(np.hypot(*u)-ro)<.01 and abs(np.hypot(*v)-ro)<.01 and p['zc'][0]<(u[1]+v[1])/2<p['zc'][1]: ec.append((nc,(len(H) if nc==4 else len(Q))-1,3+i,abs(u[1]-v[1])*s,yl_))
            if m=='strap' and -260<cen[j][0]<0 and z<R+p['ts']:
                for i in range(nc):
                    u,v=N[c[i]],N[c[(i+1)%nc]]
                    if abs(u[1]-R)<.01 and abs(v[1]-R)<.01: es.append((nc,(len(H) if nc==4 else len(Q))-1,3+i,k,(u[0]+v[0])/2,abs(u[0]-v[0]),i))
            if m=='strap' and cen[j][0]>0 and np.hypot(*cen[j])<R+p['ts']:
                for i in range(nc):
                    u,v=N[c[i]],N[c[(i+1)%nc]]
                    if abs(np.hypot(*u)-R)<.01 and abs(np.hypot(*v)-R)<.01: ed.append((nc,(len(H) if nc==4 else len(Q))-1,3+i,k,(u[1]+v[1])/2,abs(u[1]-v[1])))
    X=np.zeros(((2*len(sl)+1)*n2,3))
    for k in range(len(sl)+1):
        X[2*k*n2:(2*k+1)*n2]=np.c_[N[:,0],np.full(n2,ys[k]),N[:,1]]
        if k<len(sl): X[(2*k+1)*n2:(2*k+2)*n2]=np.c_[N[:,0],np.full(n2,(ys[k]+ys[k+1])/2),N[:,1]]
    H=np.array(H,int).reshape(-1,20); Q=np.array(Q,int).reshape(-1,15); u_=np.unique(np.r_[H.ravel(),Q.ravel()]); mp=np.zeros(len(X),int); mp[u_]=np.arange(len(u_)); X=X[u_];H=mp[H];Q=mp[Q]; nh=len(H); nE=nh+len(Q)
    mat=np.array([m[0] for m in mh+mq],dtype='U12'); lay=np.array([m[1] for m in mh+mq])
    def V_(A,n):
        a,b=X[A[:,:n]],X[A[:,n:2*n]]; return .5*abs((a[...,0]*np.roll(a[...,2],-1,1)-np.roll(a[...,0],-1,1)*a[...,2]).sum(1))*(b[:,0,1]-a[:,0,1])
    V=np.r_[V_(H,4),V_(Q,3)]; cen3=np.r_[X[H[:,:8]].mean(1),X[Q[:,:6]].mean(1)]; zc_,xc_=cen3[:,2],cen3[:,0]; rb_=(mat=='rib')&(abs(cen3[:,1])<4000); cA=rb_&(zc_<330)&(xc_<p['x_in']); cB=rb_&(zc_>460)&(zc_<640)&(xc_<-330); mat[cA]='ctlA'; mat[cB]='ctlB'; mc_=p.get('mc',0.); fa_=p.get('fa',.6); RA=RT+mc_*fa_/2/V[cA].sum(); RB=RT+mc_*(1-fa_)/2/V[cB].sum(); mst=p.get('mstrap',0.); sb_=mat=='strap'; RS=RT+mst/2/V[sb_].sum(); rho=np.where(cA,RA,np.where(cB,RB,np.where(sb_,RS,RT))); mass=rho*V; ym=(ys[1:]+ys[:-1])/2; dy=np.diff(ys); g=p['g']
    yy=np.linspace(0,1,41)[None]*dy[:,None]+ys[:-1,None]; pr=qveh((yy-p['yoff'])).mean(1)*g/(2*R)       # 층별 압력(반모델 합 = pr*R*dy)
    # 단위별 링크 힘: 국부 하중에서 출발해 힘/모멘트 평형을 맞춤
    yb=np.linspace(-4000,4000,9); yc=(yb[1:]+yb[:-1])/2; Lf=pr*R*dy; q0=np.zeros(8)
    un=lambda y:np.clip(np.searchsorted(yb,y)-1,0,7)
    np.add.at(q0,un(ym),Lf); np.add.at(q0,un(cen3[:,1]),mass*g); FT=Lf.sum()+mass.sum()*g; MT=(Lf*ym).sum()+(mass*g*cen3[:,1]).sum()
    lugm=np.char.startswith(mat,'lug'); ul=un(cen3[:,1]); yl=np.array([ (V[lugm&(ul==u)]*cen3[lugm&(ul==u),1]).sum()/V[lugm&(ul==u)].sum() for u in range(8)])
    A=np.array([np.ones(8),yl])
    # 보 이론 굽힘 모멘트의 제곱합을 최소로 하는 단위별 전류 배분 (상한 qcap)
    from scipy.optimize import minimize
    yg=np.linspace(ys[0],4000,241); Wl=np.r_[Lf,mass*g]; Yl=np.r_[ym,cen3[:,1]]; ho=np.histogram(Yl,yg,weights=Wl)[0]; yc_=(yg[1:]+yg[:-1])/2
    mk=lambda f_:np.array([(f_*np.maximum(Y-yc_,0)).sum() for Y in yg])/1e9     # kN*m*1e.. 스케일
    M0=mk(ho); Mu=np.array([mk(np.histogram(cen3[lugm&(ul==u),1],yg,weights=V[lugm&(ul==u)]/V[lugm&(ul==u)].sum())[0]*1e6) for u in range(8)])
    sc=1e6; fo=lambda v:((M0-v@Mu)**2).sum()+p.get('rg',.002)*((v-q0/sc)**2).sum()
    rs=minimize(fo,q0/sc,method='SLSQP',bounds=[(.1,p.get('qcap',2.15))]*8,constraints=[dict(type='eq',fun=lambda v:(A@v-np.array([FT,MT])/sc)/np.array([1,4000.]))],options=dict(maxiter=500,ftol=1e-10)); qf=rs.x*sc; dq=qf-q0
    print('QP',rs.success,'Mmax MN m(half)',round(abs(M0-rs.x@Mu).max(),3),'before',round(abs(M0-(q0/sc)@Mu).max(),3))
    if p['uni']:
        FC_=p['contact']/2; w0=(1+p['slope']*yl/4000)*(1+np.array(p['trim'])); yct=(yl.sum()/8 if 0 else 0.)
        a0=(FT-FC_)/w0.sum(); qf=a0*w0; Mres=(qf*yl).sum()-MT; p['_cm']=-Mres if FC_ else 0.; dq=qf-q0; Mb=M0-(qf/sc)@Mu
        print('균일: 힘 중심',round((qf*yl).sum()/qf.sum(),1),'하중 중심',round(MT/FT,1),'남는 요 모멘트 MN m',round(2*Mres/1e9,3),'보 굽힘 최대(반)',round(abs(Mb).max(),3))
    if p.get('dry'): return dict(Mres=2*Mres/1e9,yl=yl.tolist(),kg=float(mass.sum()*2e3),F=FT*2/1e6,qf=(qf/qf.mean()).round(3).tolist())
    acs=[]
    for m in np.unique(mat[~lugm]): acs.append((m,[g,0,0]))
    rw=np.array(p['rows']); rw=rw/rw.sum(); mat=mat.astype('U12')
    for u in range(8):
        for r in range(4):
            i=lugm&(ul==u)&(mat=='lug%d'%r); mat[i]='lug%du%d'%(r,u); acs.append(('lug%du%d'%(r,u),[g-qf[u]*rw[r]/mass[i].sum(),0,0]))
    job=W+tag
    # 받침 팔(arm), 받침 판(aplt), 세로 판(bh)은 완전 적분 C3D20. 요소를 바꿔도 팔의 좌굴 배율은 같았음(감차 적분 문제가 아님)
    with open(job+'.inp','w') as o:
        o.write('*NODE,NSET=NALL\n'); np.savetxt(o,np.c_[np.arange(1,len(X)+1),X],fmt='%d,%.8g,%.8g,%.8g')
        for m in np.unique(mat):
            for ty,A_,off in(('C3D20R',H,0),('C3D15',Q,nh)):
                i=np.where(mat[off:off+len(A_)]==m)[0]
                if len(i):
                    o.write(f'*ELEMENT,TYPE={"C3D20" if ty=="C3D20R" and m in("arm","aplt","bh") else ty},ELSET=E{m}\n'); B=np.c_[i+off+1,A_[i]+1]
                    if ty=='C3D20R': o.write('\n'.join(','.join(map(str,b[:12]))+',\n'+','.join(map(str,b[12:])) for b in B)+'\n')
                    else: np.savetxt(o,B,fmt='%d',delimiter=',')
        o.write(f'*MATERIAL,NAME=TI\n*ELASTIC\n114000.,.34\n*DENSITY\n{RT:.6g}\n*MATERIAL,NAME=TP\n*ELASTIC\n114000.,.34\n*DENSITY\n{RA:.6g}\n*MATERIAL,NAME=TB\n*ELASTIC\n114000.,.34\n*DENSITY\n{RB:.6g}\n*MATERIAL,NAME=TS\n*ELASTIC\n114000.,.34\n*DENSITY\n{RS:.6g}\n'+''.join(f'*SOLID SECTION,ELSET=E{m},MATERIAL={dict(ctlA="TP",ctlB="TB",strap="TS").get(str(m),"TI")}\n' for m in np.unique(mat)))
        wr=lambda n,d:o.write(''.join(f'{i+1},{d},{d}\n' for i in n)); o.write('*BOUNDARY\n'); wr(np.where(abs(X[:,2])<.01)[0],3)
        z0=np.where((abs(X[:,2])<.01)&(abs(X[:,0]-XB)<.01))[0]; fx=[z0[np.argmin(abs(X[z0,1]-a))] for a in(-3000,3000)]; wr(fx,1); wr([z0[np.argmin(abs(X[z0,1]))]],2)
        o.write('*STEP\n'+(f"*BUCKLE\n{p.get('nev',6)},{p.get('btol',1e-4)},{p.get('ncv',40)},3000\n" if p.get('buckle') else '*STATIC,SOLVER=SPOOLES\n')+'*DLOAD\n')
        for m,a in acs: o.write(f'E{m},GRAV,{abs(a[0]):.9g},{np.sign(a[0]):.0f}.,0.,0.\n')
        f_=405/(R+p['ts']+p['ra']); za,zb=p['zc'][0]*f_,p['zc'][1]*f_; k0=ed[0][3]; dz_=sum(e_[5] for e_ in ed if e_[3]==k0 and za<e_[4]<zb); be=p['beta']; print('발사체 압력 집중 비율',be,'폭',round(dz_,1))
        for nc,i,fc,k,ze,_ in ed:
            wz=2/KARC*(1+np.sqrt(max(0,1-(ze/R)**2)))
            if pr[k]>0: o.write(f'{i+1+(0 if nc==4 else nh)},P{fc},{pr[k]*wz:.6g}\n')
        fs_=np.zeros(len(X)); sx_=0.
        near=np.array([t_[0] in 'RFG' for _,t_ in sl]); rk_=[k_ for k_,(_,t_) in enumerate(sl) if t_[0]=='R']; own=np.array([rk_[int(np.argmin([abs(ym[q_]-ym[k_]) for q_ in rk_]))] for k_ in range(len(sl))])
        pcell=np.zeros(len(sl))
        for q_ in rk_:
            g_=own==q_; pcell[g_&near]=(pr[g_]*dy[g_]).sum()/dy[g_&near].sum()
        for nc,i,fc,k,xe,wd,j in es:
            cth=xe/R
            if cth<np.cos(ARC) or sl[k][1][0] not in 'RFG': continue   # 옆 받침은 리브 둘레에만 닿음
            pz=pcell[k]*2/KARC*(1+cth); tx=pz*cth/np.sqrt(1-cth*cth); o.write(f'{i+1+(0 if nc==4 else nh)},P{fc},{pz:.6g}\n')
            e_=(H if nc==4 else Q)[i]; j2=(j+1)%nc; F_=tx*wd*dy[k]; sx_+=F_
            fs_[e_[[j,j2,nc+j,nc+j2]]]-=F_/12; fs_[e_[[2*nc+j,3*nc+j,4*nc+j,4*nc+j2]]]+=F_/3
        o.write('*CLOAD\n'+''.join(f'{i+1},1,{fs_[i]:.7g}\n' for i in np.where(fs_!=0)[0])+'*DLOAD\n'); print('옆 받침이 다리에 주는 X힘 MN(전체)',round(2*fs_.sum()/1e6,3))
        if ec:
            pc=p['contact']/2/sum(q_[3] for q_ in ec); cs_=p['_cm']/sum(pc*q_[3]*q_[4]**2 for q_ in ec); print('접촉 기울기',round(cs_*4000,2)); print('접촉 압력 MPa(리브 가장자리)',round(pc,1))
            if len(p['sh']) or p['contact']<0:
                fl_=np.zeros(len(X))
                for nc,i,j,ar_,ye in ec:
                    e_=(H if nc==4 else Q)[i]; j2=(j+1)%nc; F_=pc*(1+cs_*ye)*ar_; fl_[e_[[j,j2,nc+j,nc+j2]]]-=F_/12; fl_[e_[[2*nc+j,3*nc+j,4*nc+j,4*nc+j2]]]+=F_/3
                print('어깨 받침 X힘 MN(전체)',2*fl_.sum()/1e6); o.write('*CLOAD\n'+''.join(f'{i+1},1,{-fl_[i]:.7g}\n' for i in np.where(fl_!=0)[0]))
            else:
              for nc,i,fc,_,ye in ec: o.write(f'{i+1+(0 if nc==4 else nh)},P{fc},{pc*(1+cs_*ye):.6g}\n')
        o.write('*NODE FILE\nU\n*NODE PRINT,NSET=NALL,TOTALS=ONLY\nRF\n'+''.join(f'*EL PRINT,ELSET=E{m}\nS\n' for m in np.unique(mat))+'*END STEP\n')
    print(tag,'nodes',len(X),'el',nE,'F MN',round(FT*2/1e6,2),'unit',(qf/qf.mean()).round(2),'dq/q',(dq/qf).round(2),'kg',round(mass.sum()*2e3),flush=True)
    r=subprocess.run(['timeout','3000','ccx',job],cwd=W,env=dict(os.environ,OMP_NUM_THREADS=str(p['nthr']),CCX_NPROC_EQUATION_SOLVER=str(p['nthr'])),capture_output=True,text=True)
    if r.returncode or '*ERROR' in r.stdout: print(r.returncode,r.stdout[-900:],r.stderr[-200:]); raise SystemExit(1)
    if p.get('buckle'):
        t_=open(job+'.dat').read(); i_=t_.find('B U C K L I N G'); t_=t_[i_:i_+500] if i_>=0 else t_[:300]; print(t_); open(W+tag+'.buckle.txt','w').write(t_)
        md=[];cur=None
        for l in open(job+'.frd'):
            if l.startswith(' -4'): cur=[] if l.split()[1]=='DISP' else None
            elif l.startswith(' -1') and cur is not None: cur.append([int(l[3:13])]+[float(l[13+12*j:25+12*j]) for j in range(3)])
            elif l.startswith(' -3') and cur: md.append(np.array(cur));cur=None
        np.savez(W+tag+'.modes.npz',X=X,H=H,mat=mat,md=np.array([m[:,1:] for m in md if len(m)==len(X)]))
        with open(W+tag+'.buckle.txt','a') as o_:
            for n_,m_ in enumerate(md):
                i_=m_[np.linalg.norm(m_[:,1:],axis=1).argmax(),0].astype(int)-1; ln='모드장 %d 최대 변형 위치 x %.0f y %.0f z %.0f'%(n_,*X[i_]); print(ln); o_.write(ln+'\n')
        for e in('.dat','.frd','.inp','.sta','.cvg','.12d'):
            if os.path.exists(job+e): os.remove(job+e)
        return
    pk=np.zeros(nE); sm=np.zeros((nE,6)); cn=np.zeros(nE); vm=lambda S:np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-S[:,2])**2+(S[:,2]-S[:,0])**2)+3*(S[:,3:]**2).sum(1)); dat=open(job+'.dat').read()
    for blk in dat.split('stresses')[1:]:
        a=np.array([l.split() for l in blk.split('\n')[2:] if len(l.split())==8],float)
        if len(a): i=a[:,0].astype(int)-1; S=a[:,2:]; np.maximum.at(pk,i,vm(S)); np.add.at(sm,i,S); np.add.at(cn,i,1)
    sm/=np.maximum(cn,1)[:,None]; net=vm(sm); U=np.zeros_like(X); on=False
    for l in open(job+'.frd'):
        if l.startswith(' -4'): on=l.split()[1]=='DISP'
        elif l.startswith(' -1') and on: U[int(l[3:13])-1]=[float(l[13+12*j:25+12*j]) for j in range(3)]
        elif l.startswith(' -3'): on=False
    rf=[l for l in dat.split('total force')[1].split('\n')[1:4] if l.strip()][0].split()
    b=np.array([m[:3] if m[:3]=='lug' else m for m in mat]); q=lambda v,m,a:(lambda i:float(v[m][i][np.searchsorted(np.cumsum(V[m][i]),a*V[m].sum())]))(np.argsort(v[m]))
    res=dict(tag=tag,p=p,nodes=len(X),sec=time.time()-t0,total_force_MN=FT*2/1e6,unit_force_kN_half=(qf/1e3).tolist(),unit_y=yc.tolist(),RF=[float(a) for a in rf],mass_kg={m:float(mass[b==m].sum()*2e3) for m in np.unique(b)},umax=float(np.linalg.norm(U,axis=1).max()))
    for zn,zm in(('rear_ext',cen3[:,1]<-4000),('rear1m',(cen3[:,1]>=-4000)&(cen3[:,1]<-3000)),('mid',(cen3[:,1]>=-3000)&(cen3[:,1]<3000)),('front1m',cen3[:,1]>=3000)):
        for m in np.unique(b):
            k=zm&(b==m)
            if k.any(): kk=np.where(k)[0]; res[zn+'/'+m]=dict(net999=round(q(net,k,.999)),netmax=round(float(net[k].max())),pk999=round(q(pk,k,.999)),pkmax=round(float(pk[k].max())),at=cen3[kk[pk[k].argmax()]].round().tolist(),netat=cen3[kk[net[k].argmax()]].round().tolist())
    lz=np.where((abs(X[:,2])<.01)&(abs(X[:,0]-XB)<.01))[0]; lz=lz[np.argsort(X[lz,1])]; res['bow_y_ux']=[[round(float(X[i,1])),round(float(U[i,0]),2)] for i in lz[::max(1,len(lz)//14)]]
    np.savez(W+tag+'.npz',X=X,H=H,Q=Q,mat=mat,net=net,pk=pk,U=U); json.dump(res,open(W+tag+'.json','w'),indent=1)
    for e in('.dat','.frd','.inp','.sta','.cvg','.12d'):
        if os.path.exists(job+e): os.remove(job+e)
    return res
if __name__=='__main__':
    p=dict(P); p.update(json.loads(sys.argv[1])); r=solve(p,sys.argv[2])
    for k,v in (r or {}).items():
        if k!='p': print(k,v)
