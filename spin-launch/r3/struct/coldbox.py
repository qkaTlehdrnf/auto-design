"""r3 저온 코일 상자 끝부분(둥근 레이스트랙 끝 돌림) + 인장 링크 3D 모델.
평면(y,z>=0, 상하 대칭)을 2차 사각 요소로 나누고 X로 압출(C3D20R/C3D15). mm, N, MPa, t. 파워: 위 코일 하나(z=0 대칭).
도체는 앞판(2 mm 절연)과 바깥 둘레(2 mm 절연)에만 닿고 안쪽 둘레와 뒤판과는 2 mm 틈."""
import gmsh,numpy as np,json,sys,os,subprocess,time
W='/home/user/w/r3s/'
P=dict(L=1260.,ncut=0,tf=10.,tb=8.,band=30.,tib=8.,tw=8.,dia=8.,pitch=180.,wy=40.,ts=8.,lug=20.,Ls=160.,h=14.,Fend=5.5e6,uf=1.,g=4410e3,EL=5e4,nthr=2,gz=0,nf=1,ends=True,tfe=0.,tl=8.,arc=True,off=138.)
FX=(-1794.1,-1161.6); FZ=(-5823.3,2418.2); RT,RC,RL=4.43e-9,8e-9,2.0e-9
def plan(p):
    bd=p['band']; yc=4000-bd-330; y0=4000-p['L']; g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',1); o=g.model.occ
    def trk(R):
        if not p['ends']: return o.addRectangle(y0,360-R,0,p['L'],2*R)
        a=o.addDisk(yc,360,0,R,R); b=o.addRectangle(y0,360-R,0,yc-y0,2*R); return o.fuse([(2,a)],[(2,b)])[0][0][1]
    obj=[(2,trk(r)) for r in (330+bd,330,328,242,240,240-p['tib'])]
    st=[]
    pi=p['pitch']; ylim=yc if p['ends'] else 4000
    ys=np.arange(ylim-p['off'] if p['ends'] else 4000-pi/2,y0,-pi)
    zc=[(0,p['tl']),(120-p['tib']/2+4-p['tl']/2+0,0)] 
    for y in ys:
        for z0,z1 in((0,8),(120,120+p['tib']),(600-p['tib'],600),(690,698)): obj.append((2,o.addRectangle(y-p['wy']/2,z0,0,p['wy'],z1-z0)))
        obj.append((2,o.addRectangle(y-p['dia']/2,120+p['tib'],0,p['dia'],480-2*p['tib'])))
        st.append(y)
    obj.append((2,o.addRectangle(y0,8,0,ylim-y0,22))); obj.append((2,o.addRectangle(y0,0,0,ylim-y0,8))); obj.append((2,o.addRectangle(y0,690,0,ylim-y0,8)))
    ang=[0,50,-50] if p['ends'] else []
    for a in ang:
        for r0,r1 in((210,330+bd+(0 if a else 10)),):
            i=o.addRectangle(yc+r0,360-p['wy']/2,0,r1-r0,p['wy']); o.rotate([(2,i)],yc,360,0,0,0,1,np.radians(a)); obj.append((2,i))
    if p['ends']: # 원형 바깥과 z=0..8, 690..698 띠가 만나는 곳: 전체 윤곽 = 띠 합집합
        pass
    o.fragment(obj[:1],obj[1:]); o.synchronize()
    if p['ends']:
        for d,t in g.model.getEntities(2):
            x0,z0,_,x1,z1,_=g.model.getBoundingBox(d,t)
            if z1<1e-3 or z0<-1 and z1<=1e-3: o.remove([(d,t)],True)
        o.synchronize()
    # z<0, z>698 잘라내기
    a=o.addRectangle(y0-10,0,0,p['L']+10,698); ents=[e for e in g.model.getEntities(2) if e[1]!=a]
    o.intersect(ents,[(2,a)]); o.synchronize()
    for k,v in dict(MeshSizeMax=p['h'],MeshSizeMin=p['h']*.4,RecombineAll=1,RecombinationAlgorithm=1,Algorithm=8,ElementOrder=2,SecondOrderIncomplete=1,MeshSizeExtendFromBoundary=0).items(): g.option.setNumber('Mesh.'+k,v)
    g.model.mesh.generate(2); t,x,_=g.model.mesh.getNodes(); N=x.reshape(-1,3)[:,:2]; pos=np.zeros(int(t.max())+1,int); pos[t.astype(int)]=np.arange(len(t)); E=[]
    et,_,en=g.model.mesh.getElements(2)
    for k,e in zip(et,en): E+=[pos[q.astype(int)] for q in e.reshape(-1,{16:8,9:6}[k])]
    if not p['ends']: pass
    g.finalize(); return N,E,np.array(st),yc,ang
def solve(p,tag):
    t0=time.time(); N,E,st,yc,ang=plan(p); y0=4000-p['L']; bd=p['band']; wy=p['wy']
    c=np.array([N[e[:4 if len(e)==8 else 3]].mean(0) for e in E]); y,z=c.T
    d=np.where(y>yc,np.hypot(y-yc,z-360),abs(z-360)) if p['ends'] else abs(z-360)
    reg=np.full(len(c),'void',object); reg[d<240-p['tib']]='mid'; reg[(d>240-p['tib'])&(d<240)]='ib'; reg[(d>240)&(d<242)]='gap'; reg[(d>242)&(d<328)]='C'; reg[(d>328)&(d<330)]='ins'
    out=d>330; reg[out]='band'; str_=(y<yc) if p['ends'] else np.ones(len(y),bool)
    reg[out&str_&(z<30)]='blk'; reg[out&str_&(z>690)]='tw'
    near=np.min(abs(y[:,None]-st[None]),1)
    reg[(reg=='mid')&str_&(near<p['dia']/2)]='dia'
    lk=np.zeros(len(c),bool); lk|=str_&(near<wy/2)&(((z<8))|((z>120)&(z<120+p['tib']))|((z>600-p['tib'])&(z<600))|(z>690))
    if p['ends']:
        ph=np.arctan2(z-360,y-yc)
        for a in ang:
            t=d*np.sin(ph-np.radians(a)); rr=d*np.cos(ph-np.radians(a)); lk|=(y>yc-150)&(abs(t)<wy/2)&(((rr>330)&(rr<330+bd)&(reg=='band'))|((rr>240-p['tib'])&(rr<240)&(reg=='ib')))&(np.cos(ph-np.radians(a))>0)
    # 층: x 경계
    nf=p['nf']; lx=[]; x=-705-p['tf']; xs=[x]
    def add(t,n,k):
        for _ in range(n): xs.append(xs[-1]+t/n); lx.append(k)
    add(p['tf'],nf,'front'); add(2,1,'ins'); add(87,3,'cond'); add(2,1,'gap'); add(p['tb'],1,'back'); add(p['lug'],1,'lug'); add(p['Ls'],3,'strap')
    n2=len(N); nid=lambda k,half,i:(2*k+half)*n2+i; H=[];Q=[];mh=[];mq=[]
    for k,l in enumerate(lx):
        for j,(e,r) in enumerate(zip(E,reg)):
            if l in('front','back'): m='front' if l=='front' else 'back'
            elif l in('lug','strap'):
                if not lk[j]: continue
                m='lug' if l=='lug' else 'strap'
            else:
                if r in('mid','gap','void'): continue
                if r=='C':
                    if l=='gap': continue
                    m='ins' if l=='ins' else 'C'
                elif r=='ins':
                    if l!='cond': continue
                    m='ins'
                else: m={'band':'band','ib':'web','dia':'dia','blk':'blk','tw':'web'}[r]
            nc=4 if len(e)==8 else 3; cc=e[:nc]; q=e[nc:]; P2=N[cc]
            ar=np.sum(P2[:,0]*np.roll(P2[:,1],-1)-np.roll(P2[:,0],-1)*P2[:,1])
            if ar<0: cc=cc[::-1]; q=q[::-1]; q=np.r_[q[1:],q[:1]]     # +x 법선 (y,z)
            a=np.r_[nid(k,0,cc),nid(k+1,0,cc),nid(k,0,q),nid(k+1,0,q),nid(k,1,cc)]
            (H if nc==4 else Q).append(a); (mh if nc==4 else mq).append(m)
    X=np.zeros(((2*len(lx)+1)*n2,3))
    for k in range(len(lx)+1):
        X[2*k*n2:(2*k+1)*n2]=np.c_[np.full(n2,xs[k]),N]
        if k<len(lx): X[(2*k+1)*n2:(2*k+2)*n2]=np.c_[np.full(n2,(xs[k]+xs[k+1])/2),N]
    H=np.array(H,int).reshape(-1,20); Q=np.array(Q,int).reshape(-1,15); u_=np.unique(np.r_[H.ravel(),Q.ravel()]); mp=np.zeros(len(X),int); mp[u_]=np.arange(len(u_)); X=X[u_]; H=mp[H]; Q=mp[Q]; mat=np.array(mh+mq,dtype='U8'); nh=len(H); nE=nh+len(Q)
    def V_(A,n): 
        a,b=X[A[:,:n]],X[A[:,n:2*n]]; return .5*abs((a[...,1]*np.roll(a[...,2],-1,1)-np.roll(a[...,1],-1,1)*a[...,2]).sum(1))*(b[:,0,0]-a[:,0,0])
    V=np.r_[V_(H,4),V_(Q,3)]; cen=np.r_[X[H[:,:8]].mean(1),X[Q[:,:6]].mean(1)]
    rho=np.where(mat=='C',RC,np.where((mat=='ins')|(mat=='strap'),RL,RT)); mass=rho*V
    # 도체 체적력(N/mm3)
    ic=mat=='C'; cy,cz=cen[:,1],cen[:,2]; turn=(cy>yc)&bool(p['ends']); A=87.*86.; s=(cz-360)/285.
    r_=np.hypot(cy-yc,cz-360); fx=np.where(turn,np.interp(np.clip(s,-1,1),[-1,1],FX),np.where(cz<360,FX[0],FX[1]))*p['uf']/A
    fx=fx*np.where(turn,285./np.maximum(r_,1),1.)
    w=p['Fend']/(2*285.)/A*np.where(turn,285./np.maximum(r_,1),1.)
    fy=np.where(turn,w*(cy-yc)/np.maximum(r_,1),0.); fz=np.where(turn,w*(cz-360)/np.maximum(r_,1),np.where(cz<360,FZ[0],FZ[1])*p['uf']/A)
    f=np.zeros((len(X),3)); B=np.c_[fx,fy,fz]*(V*ic)[:,None]
    # C3D20 등분포 등가 절점력: 모서리 -1/12, 중간 1/6;  C3D15: 모서리 -1/9.. 근사로 모서리 0, 중간 1/9
    for i in np.where(ic)[0]:
        if i<nh: a=H[i]; wt=np.r_[np.full(8,-1/8),np.full(12,1/6)]
        else: a=Q[i-nh]; wt=np.r_[np.full(6,0.),np.full(9,1/9)]
        f[a]+=wt[:,None]*B[i]
    job=W+tag
    with open(job+'.inp','w') as o:
        o.write('*NODE,NSET=NALL\n'); np.savetxt(o,np.c_[np.arange(1,len(X)+1),X],fmt='%d,%.8g,%.8g,%.8g')
        for m in np.unique(mat):
            for ty,A_,off in(('C3D20R',H,0),('C3D15',Q,nh)):
                i=np.where(mat[off:off+len(A_)]==m)[0]
                if len(i):
                    o.write(f'*ELEMENT,TYPE={ty},ELSET=E{m}\n'); Bq=np.c_[i+off+1,A_[i]+1]
                    if ty=='C3D20R': o.write('\n'.join(','.join(map(str,b[:12]))+',\n'+','.join(map(str,b[12:])) for b in Bq)+'\n')
                    else: np.savetxt(o,Bq,fmt='%d',delimiter=',')
        for m in np.unique(mat):
            E_={'C':1e5,'ins':5e3,'strap':p['EL']}.get(m,114000.); rr=RC if m=='C' else RL if m in('ins','strap') else RT
            o.write(f'*MATERIAL,NAME=M{m}\n*ELASTIC\n{E_},.3\n*DENSITY\n{rr}\n*SOLID SECTION,ELSET=E{m},MATERIAL=M{m}\n')
        o.write('*BOUNDARY\n'); wr=lambda n,dof:o.write(''.join(f'{i+1},{dof},{dof}\n' for i in n)); e=.01
        wr(np.where(abs(X[:,2])<e)[0],3); wr(np.where(abs(X[:,1]-y0)<e)[0],2)
        if not p['ends']: wr(np.where(abs(X[:,1]-4000)<e)[0],2)
        we=np.where(abs(X[:,0]-xs[-1])<e)[0]; wr(we,1)
        o.write('*STEP\n*STATIC,SOLVER=SPOOLES\n*DLOAD\n'+''.join(f'E{m},GRAV,{p["g"]:.9g},1.,0.,0.\n' for m in np.unique(mat))+'*CLOAD\n')
        for i in np.where(abs(f).sum(1)>0)[0]:
            for k in range(3): o.write(f'{i+1},{k+1},{f[i,k]:.7g}\n')
        o.write('*NODE FILE\nU\n'+''.join(f'*EL PRINT,ELSET=E{m}\nS\n' for m in np.unique(mat))+'*END STEP\n')
    print(tag,'nodes',len(X),'el',nE,'links',len(we),'Fcoil MN',(f.sum(0)/1e6).round(3),'inertia',(mass.sum()*p['g']/1e6).round(3),flush=True)
    r=subprocess.run(['timeout','1300','ccx',job],cwd=W,env=dict(os.environ,OMP_NUM_THREADS=str(p['nthr']),CCX_NPROC_EQUATION_SOLVER=str(p['nthr'])),capture_output=True,text=True)
    if r.returncode or '*ERROR' in r.stdout: print(r.returncode,r.stdout[-1000:],r.stderr[-200:]); raise SystemExit(1)
    pk=np.zeros(nE); sm=np.zeros((nE,6)); cn=np.zeros(nE); vm=lambda S:np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-S[:,2])**2+(S[:,2]-S[:,0])**2)+3*(S[:,3:]**2).sum(1))
    for blk in open(job+'.dat').read().split('stresses')[1:]:
        a=np.array([l.split() for l in blk.split('\n')[2:] if len(l.split())==8],float)
        if len(a): i=a[:,0].astype(int)-1; S=a[:,2:]; np.maximum.at(pk,i,vm(S)); np.add.at(sm,i,S); np.add.at(cn,i,1)
    sm/=np.maximum(cn,1)[:,None]; net=vm(sm); U=np.zeros_like(X); on=False
    for l in open(job+'.frd'):
        if l.startswith(' -4'): on=l.split()[1]=='DISP'
        elif l.startswith(' -1') and on: U[int(l[3:13])-1]=[float(l[13+12*j:25+12*j]) for j in range(3)]
        elif l.startswith(' -3'): on=False
    inn=(cen[:,1]>y0+200)
    q=lambda v,m,a:(lambda i:float(v[m][i][np.searchsorted(np.cumsum(V[m][i]),a*V[m].sum())]))(np.argsort(v[m]))
    res=dict(tag=tag,p=p,nodes=len(X),sec=time.time()-t0,mass_kg_model={m:float(mass[mat==m].sum()*1e3) for m in np.unique(mat)},umax=float(np.linalg.norm(U,axis=1).max()))
    for m in np.unique(mat):
        k=(mat==m)&inn; k2=np.where(k)[0]; res[m]=dict(net999=q(net,k,.999),netmax=float(net[k].max()),pk999=q(pk,k,.999),pkmax=float(pk[k].max()),at=cen[k2[pk[k].argmax()]].round().tolist(),netat=cen[k2[net[k].argmax()]].round().tolist())
    # 링크별 힘
    L=[]; k=np.where((mat=='strap')&(abs(cen[:,0]-(xs[-1]-p['Ls']/2))<p['Ls']/6))[0]; keys=[]
    Fl={}
    cl=lambda i:(round(float(cen[i,1]-0)/1.),) 
    import scipy.cluster.hierarchy as hc
    lab=hc.fcluster(hc.linkage(cen[k][:,1:],'single'),22,'distance') if len(k)>1 else [1]
    for a in np.unique(lab):
        i=k[lab==a]; area=V[i].sum()/(p['Ls']/3); F=(sm[i,0]*V[i]).sum()/(p['Ls']/3); L.append([*cen[i][:,1:].mean(0).round(0).tolist(),round(float(F/1e3),1),round(float(F/area),0),round(float(pk[i].max()),0)])
    res['links_y_z_kN_MPa_pk']=L; np.savez(W+tag+'.npz',X=X,H=H,Q=Q,mat=mat,net=net,pk=pk,U=U); json.dump(res,open(W+tag+'.json','w'),indent=1)
    for e in('.dat','.frd','.inp','.sta','.cvg','.12d'):
        if os.path.exists(job+e): os.remove(job+e)
    return res
if __name__=='__main__':
    p=dict(P); p.update(json.loads(sys.argv[1])); r=solve(p,sys.argv[2])
    for k,v in r.items():
        if k!='p': print(k,v)
