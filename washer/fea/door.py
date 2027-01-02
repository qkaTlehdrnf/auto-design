"""문 묶음 힘 해석 (선형, 맞닿은 면은 붙은 것으로 봄): 강판 테 + 경첩판 + PC/ABS 고리 + 유리 그릇 + 누름 테 + 걸쇠 + 나사. 앞 유리 (lens) 와 고리의 경첩 쪽·갈비는 빼고 고리는 단순한 꼴 (판 2.5 + 안팎 벽 + 기둥) 로 봄 (나쁜 쪽).
짐: 물이 가득 (314 N), 잠긴 문 왼쪽 끝을 370·550 N 으로 당김. 쓰기: door.py mesh [크기] / door.py run"""
import sys,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(H); sys.path.insert(0,H)
T=os.environ.get('DT','/tmp/doorfea/'); os.makedirs(T,exist_ok=True); CX,CZ=300.,440.
def geo():
    import cadquery as cq; src=open(W+'/build.py').read(); ns={'__file__':W+'/build.py','__name__':'x'}; exec(src[:src.index('# ================= R 회전체')],ns)
    sub=src[src.index('BP=[(404.8'):]; exec('DZ=CZ-530.0\n'+sub[:sub.index('\n')],ns)
    b=src[src.index("_hs=box(478"):]; b=b[:b.index("for x,z in BP: P['door_inner']")].replace('-7.98','-8.0').replace('-7.62','-7.6').replace('-3.5','-3.6'); exec("CHR=200.;LIPR=184.2\n"+b,ns)
    P=ns['P']; out=[]
    def wr(n,s): cq.exporters.export(cq.Workplane(obj=s),T+n+'.step'); out.append(n)
    for n in ('door_bowl','bowl_pad','door_inner'): wr(n,P[n]['s'])
    L=lambda n:cq.importers.importStep(f'{W}/cad/parts/{n}.step').val()
    yc=ns['yc']; BP,HK=ns['BP'],ns['HK']
    yt,box,U,rev=ns['yt'],ns['box'],ns['U'],ns['rev']; ring=U(rev([(196,-27.6),(198.6,-27.6),(198.6,-10.5),(229.5,-10.5),(229.5,-20),(232,-20),(232,-8),(196,-8)]),*[yc(5,-20.5,-9,x,z) for x,z in BP+HK]).cut(box(478,560,-40,0,0,900)).cut(box(440,560,-40,-11,CZ-165,CZ+165)); frame=rev([(200,-25),(218,-25),(218,-19),(216.4,-19),(216.4,-23.4),(201.6,-23.4),(201.6,-12.5),(200,-12.5)]).cut(box(476.3,560,-40,0,0,900))   # C 꼴 단면을 그대로 돌림 (실제 STEP 은 메시가 깨짐; 나사 구멍 둘레 꼴은 뺌)
    bolts={f'bolt_{i}':yc(2,-25.5,-6.0,x,z) for i,(x,z) in enumerate(BP)}; bolts.update({f'hb_{i}':yc(2,-25.5,-5.22,x,z) for i,(x,z) in enumerate(HK)})
    for k,s in bolts.items():   # 나사: 고리 기둥과 강판 테의 구멍을 메우고 머리 쪽은 누름 테와 붙음
        x,z=(BP+HK)[list(bolts).index(k)]; frame=frame
        wr(k,s)
    wr('door_ring',ring); wr('door_frame',frame)
    wr('hinge_door',L('hinge_door'))
    hk=L('door_hook').translate(cq.Vector(0,0,0)); wr('door_hook',hk.translate(cq.Vector(0,-.28,0)) if 0 else hk)
    import json; json.dump(out,open(T+'parts.json','w'))
MAT=dict(door_bowl=(70000,.22),bowl_pad=(6.,.47),door_ring=(2300,.38)); ST=(206000,.3)
def mesh(h):
    import gmsh,json; N=json.load(open(T+'parts.json')); gmsh.initialize(); gmsh.option.setNumber('General.NumThreads',4); gmsh.option.setNumber('General.Terminal',0); o=gmsh.model.occ
    vs=[];own=[]
    order=[n for n in N if n.startswith(('bolt','hb'))]+[n for n in N if not n.startswith(('bolt','hb','door_ring'))]+['door_ring']
    for n in order:
        for v in o.importShapes(T+n+'.step'):
            if v[0]==3: vs.append(v); own.append(n)
    gmsh.option.setNumber('Geometry.ToleranceBoolean',2e-3)
    _,mp=o.fragment(vs[:1],vs[1:]); o.synchronize(); lab={}
    for n,ps in zip(own,mp):
        for d,t in ps:
            if d==3 and t not in lab: lab[t]=n
    for k,v in dict(MeshSizeMax=h,MeshSizeMin=h/5,MeshSizeFromCurvature=10,Algorithm3D=int(os.environ.get('A3','10')),Optimize=1).items(): gmsh.option.setNumber('Mesh.'+k,v)
    gmsh.option.setNumber('Mesh.Algorithm',int(os.environ.get('A2','6')))
    gmsh.model.mesh.generate(3); gmsh.option.setNumber('Mesh.SecondOrderLinear',1); gmsh.model.mesh.setOrder(2)
    t,X,_=gmsh.model.mesh.getNodes(); ix=np.zeros(int(t.max())+1,int); ix[t.astype(int)]=np.arange(len(t)); E=[];M=[]; names=sorted(set(lab.values()))
    for tag,n in lab.items():
        e=gmsh.model.mesh.getElementsByType(11,tag)[1].reshape(-1,10); E.append(ix[e.astype(int)]); M+= [names.index(n)]*len(e)
    gmsh.finalize(); E=np.vstack(E); E=E[:,[0,1,2,3,4,5,6,7,8,9]]; X=X.reshape(-1,3); use=np.unique(E); mp_=np.full(len(X),-1); mp_[use]=np.arange(len(use))
    np.savez(T+'m.npz',X=X[use],E=mp_[E],M=np.array(M),names=names); print('마디',len(use),'요소',len(E),{n:int((np.array(M)==i).sum()) for i,n in enumerate(names)})
def run():
    import solve as S, scipy.sparse as sp, scipy.sparse.csgraph as cg
    d=np.load(T+'m.npz'); X,E,M,names=d['X'],d['E'],d['M'],list(d['names']); n=len(X)
    g=sp.coo_matrix((np.ones(len(E)*3),(np.repeat(E[:,0],3),E[:,1:4].ravel())),(n,n)); nc,cl=cg.connected_components(g,False); corner=np.unique(E[:,:4]); u_,c_=np.unique(cl[corner],return_counts=True); big=u_[c_.argmax()]
    print('덩어리',len(u_),c_); 
    for k,nm in enumerate(names): w=cl[E[M==k][:,0]]; print('  ',nm,'이어짐',round(float((w==big).mean()),2))
    ok=cl[E[:,0]]==big; E,M=E[ok],M[ok]; D=np.array([S.Dm(*MAT.get(nm,ST)) for nm in names]); K=S.assemble(X,E,D[M])
    diag=K.diagonal(); free=np.where(diag==0)[0]
    nd=lambda nm:np.unique(E[M==names.index(nm)])
    # 경첩: 눈 안쪽 면을 핀 둘레 반지름 방향만 잡음 (벌칙), z 는 맨 아래 눈 한 줄
    hn=nd('hinge_door'); r=np.hypot(X[hn,0]-525,X[hn,1]+22); eye=hn[r<r.min()+.12]; print('눈 마디',len(eye),'안 반지름',r.min().round(2))
    I,J,V=[],[],[]; kp=1e5
    for i in eye:
        a=np.array([X[i,0]-525,X[i,1]+22])/np.hypot(X[i,0]-525,X[i,1]+22)
        for p in range(2):
            for q in range(p,2): I.append(3*i+p); J.append(3*i+q); V.append(kp*a[p]*a[q])
    K=K+sp.coo_matrix((V,(I,J)),K.shape).tocsr()
    hp=np.r_[nd('hb_0'),nd('hb_1')]; hp=hp[X[hp,1]>-5.3]; print('걸쇠 나사 머리 마디',len(hp)); 
    fix=np.r_[free,3*hp+1,3*eye[np.abs(X[eye,2]-X[eye,2].min())<.5]+2]
    # 물: 유리 드럼 쪽 면 (반지름 < 146.7 에서 혀가 막음) 물머리 z914
    gl=E[M==names.index('door_bowl')]; fc={}
    for el in gl:
        for f in ((0,1,2,4,5,6),(0,1,3,4,9,7),(1,2,3,5,8,9),(0,2,3,6,8,7)):
            k=tuple(sorted(el[list(f[:3])])); fc[k]=None if k in fc else (el[list(f)],el[:4])
    F=np.zeros((n,3)); 
    for v in fc.values():
        if v is None: continue
        f,el=v; p=X[f[:3]]; nn=np.cross(p[1]-p[0],p[2]-p[0])/2; m=p.mean(0)
        if nn@(m-X[el].mean(0))<0: nn=-nn
        u=nn/np.linalg.norm(nn); rr=np.hypot(m[0]-CX,m[2]-CZ); rad=np.array([m[0]-CX,0,m[2]-CZ])/max(rr,1)
        if (u[1]>.15 or u@rad>.3) and m[1]>25 and not (u@rad<-.1): F[f[3:]]+=-nn*9.81e-6*(914-m[2])/3
    print('물 힘',F.sum(0).round(1))
    rg=nd('door_ring'); ed=rg[(X[rg,0]<X[rg,0].min()+6)&(np.abs(X[rg,2]-CZ)<35)]; P=np.zeros((n,3)); P[ed,1]=-1/len(ed)
    L=[('물 가득',F),('370 N (물 + 손)',F*170/314+P*200 if 0 else P*370),('550 N 당김',P*550),('물 가득 + 200 N 당김',F+P*200)]
    U=S.solve(K,np.stack([f.ravel() for _,f in L],1),fix); U=U.reshape(n,3,-1); R={}
    used=np.unique(E); 
    for k,(nm,f) in enumerate(L):
        u=U[:,:,k]; s=S.stress(X,E,D[M],u); v=S.vm(s); o={}
        for p in ('door_bowl','door_ring','door_frame','hinge_door','door_inner'):
            q=nd(p); w=v[q]
            # 재료 경계 마디는 평균이 섞이므로 그 부품 안에만 있는 마디로
            other=np.unique(E[M!=names.index(p)]); q=np.setdiff1d(q,other); q=q[~np.isin(q,np.r_[eye,hp])]; w=v[q]; j=w.argmax(); o[p]=dict(처짐_y=[round(float(u[q,1].min()),2),round(float(u[q,1].max()),2)],응력_최고=round(float(w[j])),자리=[round(float(c)) for c in X[q[j]]],응력_99_9=round(float(np.percentile(w,99.9))))
        gb=nd('door_bowl'); lip=gb[(np.abs(np.hypot(X[gb,0]-CX,X[gb,2]-CZ)-147)<3)&(X[gb,1]>25)]; o['고무 닿는 자리 유리 y']=[round(float(u[lip,1].min()),2),round(float(u[lip,1].max()),2)] if len(lip) else None
        r_=S.stress; o['걸쇠 쪽·경첩 쪽 힘']=None; R[nm]=o; print(nm); [print('   ',a,b) for a,b in o.items()]
    import json; json.dump(R,open(W+'/door_fea.json','w'),ensure_ascii=False,indent=1); np.savez(T+'u.npz',U=U)
if __name__=='__main__':
    if sys.argv[1]=='mesh': (None if os.path.exists(T+'parts.json') else geo()); mesh(float(sys.argv[2]) if len(sys.argv)>2 else 7)
    else: run()
