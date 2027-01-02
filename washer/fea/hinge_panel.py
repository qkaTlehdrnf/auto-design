"""열린 문에 15 kg: 앞판 + 보강 상자 + 경첩 본체 쪽 + 오른 옆판 앞 (탄성, 닿음은 한쪽 방향 스프링을 되풀이로 켜고 끔). 접착 보강대·문 고무·나사 미끄럼은 뺌.
쓰기: hinge_panel.py mesh / run. 짐: 경첩 핀 높이에 위아래 힘 + 문 끝 힘의 굽힘."""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(H); sys.path.insert(0,H)
T=os.environ.get('DT','/tmp/hpanel/'); os.makedirs(T,exist_ok=True); SCW=[(518.,352.),(518.,528.),(528.,395.),(528.,485.)]; BN=[(78.,41.),(415.,41.)]; CUT=230.
def mesh():
    import gmsh,cadquery as cq
    L=lambda n:cq.importers.importStep((os.environ.get('PD') or f'{W}/cad/parts/')+f'{n}.step').val(); bx=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)).val()
    yc=lambda r,a,b,x,z:cq.Workplane('XZ',origin=(x,a,z)).circle(r).extrude(-(b-a)).val()
    S=dict(front=L('front_panel'),box=L('hinge_tap_1'),fixed=L('hinge_fixed'),side=L('side_panel_R').intersect(bx(560,601,0,CUT,170,770)))
    for i,(x,z) in enumerate(SCW): S[f'bolt{i}']=yc(4.5,3.2,10.,x,z)
    S['bolt4']=yc(3,5.0,8.,509,485)
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',3); o=gmsh.model.occ; vs=[];own=[]
    for n in [k for k in S if k.startswith('bolt')]+['front','box','fixed','side']:
        cq.exporters.export(cq.Workplane(obj=S[n]),T+n+'.step')
        for v in o.importShapes(T+n+'.step'):
            if v[0]==3: vs.append(v); own.append(n)
    gr=[i for i,n in enumerate(own) if n!='side']; _,mp=o.fragment([vs[i] for i in gr[:1]],[vs[i] for i in gr[1:]]); o.synchronize(); lab={}
    for i,ps in zip(gr,mp):
        for d,t in ps:
            if d==3 and t not in lab: lab[t]=own[i]
    for i,n in enumerate(own):
        if n=='side': lab[vs[i][1]]=n
    gmsh.option.setNumber('Mesh.MeshSizeMax',float(os.environ.get('MS','9'))); gmsh.option.setNumber('Mesh.MeshSizeMin',1.0); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',10); gmsh.option.setNumber('Mesh.Algorithm',int(os.environ.get('A2','6'))); gmsh.option.setNumber('Mesh.Algorithm3D',int(os.environ.get('A3','10')))
    f=gmsh.model.mesh.field; b=f.add('Box')
    for k,v in dict(VIn=3.,VOut=9.,XMin=580,XMax=602,YMin=0,YMax=10,ZMin=312,ZMax=566,Thickness=25).items(): f.setNumber(b,k,v)
    f.setAsBackgroundMesh(b); gmsh.model.mesh.generate(3); gmsh.option.setNumber('Mesh.SecondOrderLinear',1); gmsh.model.mesh.setOrder(2)
    t,X,_=gmsh.model.mesh.getNodes(); ix=np.zeros(int(t.max())+1,int); ix[t.astype(int)]=np.arange(len(t)); E=[];M=[];nm=sorted(set(lab.values()))
    for tag,n in lab.items():
        e=gmsh.model.mesh.getElementsByType(11,tag)[1].reshape(-1,10)
        if len(e): E.append(ix[e.astype(int)]); M+=[nm.index(n)]*len(e)
    gmsh.finalize(); E=np.vstack(E); X=X.reshape(-1,3); us=np.unique(E); q=np.full(len(X),-1); q[us]=np.arange(len(us)); M=np.array(M)
    np.savez(T+'m.npz',X=X[us],E=q[E],M=M,names=nm); print('마디',len(us),'요소',len(E),{n:int((M==i).sum()) for i,n in enumerate(nm)})
def run():
    YT=eval(os.environ.get('YT','(5.3,5.2,2.8)'))
    import solve as S,scipy.sparse as sp; from scipy.spatial import Delaunay
    d=np.load(T+'m.npz'); X,E,M,names=d['X'],d['E'],d['M'],list(d['names']); n=len(X); K0=S.assemble(X,E,S.Dm(206000,.3)); cor=np.unique(E[:,:4]); isc=np.zeros(n,bool); isc[cor]=1
    nd=lambda a:np.unique(E[M==names.index(a)]); B,F,D,C=nd('box'),nd('front'),nd('side'),nd('fixed')
    def pair(A,ya,Bm,yb,sg,win,gap):   # A 면 (y=ya) 마디가 B 면 (y=yb) 으로 가면 막힘. sg=+1: A 가 -y 로 갈 때 닿음
        w=lambda N,y:N[(np.abs(X[N,1]-y)<.02)&(X[N,0]>win[0])&(X[N,0]<win[1])&(X[N,2]>win[2])&(X[N,2]<win[3])]
        a=w(A,ya); b=w(Bm,yb); b=b[isc[b]]; t=Delaunay(X[b][:,[0,2]]); s=t.find_simplex(X[a][:,[0,2]]); out=[]
        for i,k in zip(a,s):
            if k<0: continue
            q=t.transform[k]; l=q[:2]@(X[i,[0,2]]-q[2]); v=b[t.simplices[k]]
            if np.ptp(X[v,2])>16: continue
            out.append((i,v,np.r_[l,1-l.sum()],sg,gap))
        return out
    Ga=pair(B,YT[0],D,YT[1],1,(584,598,310,570),.2); 
    Gb=pair(B,2.7,D,YT[2],-1,(584,598,310,570),.4)
    hk=[]; 
    for z in (250,700): hk+=pair(F,2.4,D,2.3,1,(586,598,z+3,z+13),.1)
    Ga,Gb=[[q for q in G if isc[q[0]]] for G in (Ga,Gb)]; Ga,Gb=[G[::max(1,-(-len(G)//350))] for G in (Ga,Gb)]
    print('닿을 수 있는 마디: 빗살',len(Ga),'앞 입술',len(Gb),'갈고리',len(hk))
    hb=np.concatenate([F[(np.hypot(X[F,0]-x,X[F,2]-z)<4.5)&(X[F,1]>2)] for x,z in BN]); hl=F[(X[F,0]<12.1)&(X[F,1]>1)&((np.abs(X[F,2]-256)<7)|(np.abs(X[F,2]-706)<7))]
    sd=D[(X[D,1]>CUT-.1)|(X[D,2]<170.1)|(X[D,2]>769.9)]; free=np.where(K0.diagonal()==0)[0]
    fix=np.unique(np.r_[free,(3*hb[:,None]+np.arange(3)).ravel(),3*hl+1,(3*sd[:,None]+np.arange(3)).ravel()])
    kn=C[X[C,1]<-14]; zc=440.; z=X[kn,2]-zc; z-=z.mean(); print('경첩 눈 마디',len(kn),'바닥 나사',len(hb),'왼 갈고리',len(hl))
    def load(P,Lv,m=4.6,cg=230.):   # N, 문 끝 짐 P(N) 이 축에서 Lv
        V=P+m*9.81; Mx=P*Lv+m*9.81*cg+V*22; f=np.zeros((n,3)); f[kn,2]=-V/len(kn); f[kn,1]=-Mx*z/(z@z); return f.ravel()
    import pypardiso; from scipy.optimize import nnls
    lev=463.; R={}; use=Ga+Gb+hk; m=len(use); I=[];J=[];V=[]
    for c,(i,v,l,sg,gap) in enumerate(use):
        for q,w in zip([i,*v],np.r_[1.,-l]*sg): I.append(3*q+1);J.append(c);V.append(w)
    C=sp.csr_matrix((V,(I,J)),(3*n,m)); keep=np.ones(3*n); keep[fix]=0; Pk=sp.diags(keep); K=(Pk@K0@Pk+sp.diags(1-keep)).tocsr(); K.sort_indices(); ps=pypardiso.PyPardisoSolver(mtype=2); ps.set_iparm(1,1); ps.set_iparm(2,3); ps.factorize(K)
    CC=(Pk@C).tocsc(); Y=np.hstack([ps.solve(K,np.asfortranarray(CC[:,k:k+100].toarray())).reshape(3*n,-1) for k in range(0,m,100)]); A=CC.T@Y; A=(A+A.T)/2; print('닿음 자유도',m,flush=True)
    kind=np.r_[np.zeros(len(Ga)),np.ones(len(Gb)),np.full(len(hk),2)]; Lc=np.linalg.cholesky(A+np.eye(m)*1e-7*np.trace(A)/m)
    U0={P:ps.solve(K,load(P*9.81,lev)*keep).ravel() for P in (0.,15.,22.5)}
    for tag,gt,gl,msk in (('틈 0.1 + 0.1',.1,.1,kind>=0),('틈 0.2 + 0.2 (공차 끝)',.2,.2,kind>=0),('빗살 없음 (4차 꼴)',.2,.4,kind==2)):
        for P,nm in ((0.,'문 무게만'),(15.,'15 kg'),(22.5,'22.5 kg')):
            g=np.select([kind==0,kind==1],[gt,gl],.1); w=np.where(msk)[0]; u0=U0[P]; b=-(g+CC.T@u0)[w]   # 틈 g + C'u >= 0, 힘 lam >= 0
            Lw=np.linalg.cholesky(A[np.ix_(w,w)]+np.eye(len(w))*1e-7*np.trace(A)/m); lam,_=nnls(Lw.T,np.linalg.solve(Lw,b),maxiter=20*len(w)); full=np.zeros(m); full[w]=lam; u=(u0+Y@full).reshape(n,3)
            rot=(u[kn,1]@z)/(z@z); tip=abs(rot)*(lev+22)+abs(u[kn,2].mean()); vm=S.vm(S.stress(X,E,S.Dm(206000,.3),u))
            r=dict(문끝_처짐_mm=round(float(tip),2),그중_곧게_내려감=round(float(-u[kn,2].mean()),2),빗살_힘_N=round(float(full[kind==0].sum())),입_힘_N=round(float(full[kind==1].sum())),갈고리_힘_N=round(float(full[kind==2].sum())))
            for a in ('front','side','box'):
                q=nd(a); q=q[isc[q]]; far=np.ones(len(q),bool)
                for x,zz in SCW+BN+[(509,485)]: far&=np.hypot(X[q,0]-x,X[q,2]-zz)>9
                q=q[far]; k=q[vm[q].argmax()]; r[a+'_MPa']=[round(float(vm[k])),round(float(np.percentile(vm[q],99.5))),[round(float(v)) for v in X[k]]]
            R[tag+' / '+nm]=r; print(tag,nm,r,flush=True)
    json.dump(R,open(W+'/hinge_panel.json','w'),ensure_ascii=False,indent=1)
{'mesh':mesh,'run':run}[sys.argv[1]]()
