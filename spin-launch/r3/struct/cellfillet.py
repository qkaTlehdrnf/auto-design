"""저온 상자 반복 단위(피치 180의 절반 90 mm, z>=0) 단면(x,z)을 Y로 밀어 만든 모델. 앞판-격벽 모서리를 실제 반지름으로. coldbox.py와 같은 하중."""
import gmsh,numpy as np,json,sys,subprocess,os,time
W='/home/user/w/r3s/'; X0=-705.; X1=-614.; FX=(-1794.1,-1161.6); FZ=(-5823.3,2418.2); RT,RC,RL=4.43e-9,8e-9,2e-9
P=dict(tf=8.,tb=7.,tib=7.,rc=24.,rm=6.,h=8.,hf=3.,uf=1.09,g=4410e3,nthr=2,Ls=160.,ny=(2,3,5),EL=2.5e4)
ROW=((0,16),(116,132),(588,604),(682,698))   # 클레비스 바닥 폭을 16으로(실제는 귀 2개라 더 넓음)
def solve(p,tag):
    t0=time.time(); g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',1); o=g.model.occ; tf,tb,tw,rc,rm=p['tf'],p['tb'],p['tib'],p['rc'],p['rm']; xb=X1+tb
    # 모서리 살: 중심(cx,cz), 반지름 r, 사각 r x r 안에서 원 밖
    fil=[(X0,120.,1,-1,rc),(X0,120.+tw,1,1,rm),(X0,600.,1,1,rc),(X0,600.-tw,1,-1,rm),(X0,690.,1,-1,12.)]
    big=o.addRectangle(X0-tf,0,0,xb+20+p['Ls']-X0+tf,698); T=[]
    R=lambda a,b,c,d:T.append((2,o.addRectangle(a,c,0,b-a,d-c)))
    R(X0,X1,0,698); R(X1,xb,0,698); R(X0,X0+2,0,698); R(X1-2,X1,0,698)
    for z0,z1 in((0,30),(30,32),(118,120),(120,120+tw),(600-tw,600),(600,602),(688,690)): R(X0,X1,z0,z1)
    for z0,z1 in ROW: R(X1,xb+20+p['Ls'],z0,z1)
    R(xb,xb+20,0,698)
    for cx,cz,sx,sz,r in fil:
        c=(cx+sx*r,cz+sz*r); T.append((2,o.addDisk(c[0],c[1],0,r,r)))
        if r==rc or cz==690: T.append((2,o.addDisk(c[0],c[1],0,r-2,r-2)))
        R(min(cx,c[0]),max(cx,c[0]),min(cz,c[1]),max(cz,c[1]))
    o.fragment([(2,big)],T); o.synchronize(); o.remove
    f=g.model.mesh.field; f.add('Box',1); L=[]
    for i,(cx,cz,sx,sz,r) in enumerate(fil): f.add('Box',i+10); [f.setNumber(i+10,k,v) for k,v in dict(VIn=p['hf'],VOut=p['h'],XMin=cx-tf,XMax=cx+22,YMin=cz-20,YMax=cz+20,Thickness=20).items()]; L.append(i+10)
    f.add('Min',99); f.setNumbers(99,'FieldsList',L); f.setAsBackgroundMesh(99)
    for k,v in dict(MeshSizeExtendFromBoundary=0,MeshSizeFromPoints=0,MeshSizeMin=1.,MeshSizeMax=p['h'],RecombineAll=1,RecombinationAlgorithm=1,Algorithm=8,ElementOrder=2,SecondOrderIncomplete=1).items(): g.option.setNumber('Mesh.'+k,v)
    g.model.mesh.generate(2); tg,x,_=g.model.mesh.getNodes(); N=x.reshape(-1,3)[:,:2]; pos=np.zeros(int(tg.max())+1,int); pos[tg.astype(int)]=range(len(tg)); E=[]
    et,_,en=g.model.mesh.getElements(2)
    for k,e in zip(et,en): E+=[pos[q.astype(int)] for q in e.reshape(-1,{16:8,9:6}[k])]
    g.finalize(); c=np.array([N[e[:4 if len(e)==8 else 3]].mean(0) for e in E])
    def reg(x,z):
        if x<X0: return 'front'
        lk=any(a<z<b for a,b in ROW)
        if x>xb: return ('lug' if x<xb+20 else 'strap') if lk else ('off')
        if x>X1: return 'back'
        for cx,cz,sx,sz,r in fil:
            a,b=(x-cx)*sx,(z-cz)*sz
            if 0<a<r and 0<b<r:
                d=np.hypot(a-r,b-r)
                if d>r-.02: return 'fil'
                if (r==rc or cz==690) and d>r-2.02: return 'ins'
        if z<30: return 'blk'
        if z>690 or 120<z<120+tw or 600-tw<z<600: return 'web'
        if 120+tw<z<600-tw: return 'mid'
        if x<X0+2 or z<32 and z>30 or 688<z<690: return 'ins'
        if x>X1-2 or 118<z<120 or 600<z<602: return 'gap'
        return 'C'
    rg=np.array([reg(*q) for q in c]); ys=[0.]; lay=[]
    for T_,n in zip((4.,16.,70.),p['ny']):
        for _ in range(n): ys.append(ys[-1]+T_/n)
    n2=len(N); nid=lambda k,h,i:(2*k+h)*n2+i; H=[];Q=[];mh=[];mq=[]
    for k in range(len(ys)-1):
        ym=(ys[k]+ys[k+1])/2
        for e,r in zip(E,rg):
            if r in('off','gap') or (r=='mid' and ym>4) or (r in('lug','strap') and ym>20): continue
            m='dia' if r=='mid' else r; nc=4 if len(e)==8 else 3; q,s=e[:nc],e[nc:]; P2=N[q]; ar=np.sum(P2[:,0]*np.roll(P2[:,1],-1)-np.roll(P2[:,0],-1)*P2[:,1])
            if ar>0: q=q[::-1]; s=s[::-1]; s=np.r_[s[1:],s[:1]]
            a=np.r_[nid(k,0,q),nid(k+1,0,q),nid(k,0,s),nid(k+1,0,s),nid(k,1,q)]; (H if nc==4 else Q).append(a); (mh if nc==4 else mq).append(m)
    X=np.zeros((2*len(ys)*n2,3))
    for k in range(len(ys)):
        X[2*k*n2:(2*k+1)*n2]=np.c_[N[:,0],np.full(n2,ys[k]),N[:,1]]
        if k<len(ys)-1: X[(2*k+1)*n2:(2*k+2)*n2]=np.c_[N[:,0],np.full(n2,(ys[k]+ys[k+1])/2),N[:,1]]
    H=np.array(H,int).reshape(-1,20);Q=np.array(Q,int).reshape(-1,15);u=np.unique(np.r_[H.ravel(),Q.ravel()]);mp=np.zeros(len(X),int);mp[u]=range(len(u));X=X[u];H=mp[H];Q=mp[Q];nh=len(H);mat=np.array(mh+mq);nE=len(mat)
    def V_(A,n): a,b=X[A[:,:n]],X[A[:,n:2*n]]; return .5*abs((a[...,0]*np.roll(a[...,2],-1,1)-np.roll(a[...,0],-1,1)*a[...,2]).sum(1))*(b[:,0,1]-a[:,0,1])
    V=np.r_[V_(H,4),V_(Q,3)]; cen=np.r_[X[H[:,:8]].mean(1),X[Q[:,:6]].mean(1)]; ic=mat=='C'; lo=cen[:,2]<360; ff=np.zeros((len(X),3)); B=np.zeros((nE,3))
    for w,s in((ic&lo,0),(ic&~lo,1)): v=V[w].sum(); B[w,0]=FX[s]*p['uf']*90/v; B[w,2]=FZ[s]*p['uf']*90/v
    B*=V[:,None]
    for i in np.where(ic)[0]:
        if i<nh: a=H[i]; wt=np.r_[np.full(8,-1/8),np.full(12,1/6)]
        else: a=Q[i-nh]; wt=np.r_[np.full(6,0.),np.full(9,1/9)]
        ff[a]+=wt[:,None]*B[i]
    job=W+tag; ms=sorted(set(mat))
    with open(job+'.inp','w') as o:
        o.write('*NODE,NSET=NALL\n'); np.savetxt(o,np.c_[np.arange(1,len(X)+1),X],fmt='%d,%.8g,%.8g,%.8g')
        for m in ms:
            for ty,A,of in(('C3D20R',H,0),('C3D15',Q,nh)):
                i=np.where(mat[of:of+len(A)]==m)[0]
                if len(i):
                    o.write(f'*ELEMENT,TYPE={ty},ELSET=E{m}\n')
                    for b in np.c_[i+of+1,A[i]+1]: b=list(map(str,b)); o.write(','.join(b[:12])+(',\n'+','.join(b[12:]) if len(b)>12 else '')+'\n')
        for m in ms: o.write(f"*MATERIAL,NAME=M{m}\n*ELASTIC\n{ {'C':1e5,'ins':5e3,'strap':p['EL']}.get(m,114000.)},.3\n*DENSITY\n{RC if m=='C' else RL if m in('ins','strap') else RT}\n*SOLID SECTION,ELSET=E{m},MATERIAL=M{m}\n")
        o.write('*BOUNDARY\n'); wr=lambda n,d:o.write(''.join(f'{i+1},{d},{d}\n' for i in n)); wr(np.where(abs(X[:,2])<1e-3)[0],3); wr(np.where((abs(X[:,1])<1e-3)|(abs(X[:,1]-90)<1e-3))[0],2); wr(np.where(abs(X[:,0]-(xb+20+p['Ls']))<1e-3)[0],1)
        o.write('*STEP\n*STATIC,SOLVER=SPOOLES\n*DLOAD\n'+''.join(f'E{m},GRAV,{p["g"]:.9g},1.,0.,0.\n' for m in ms)+'*CLOAD\n')
        for i in np.where(abs(ff).sum(1)>0)[0]:
            for k in range(3): o.write(f'{i+1},{k+1},{ff[i,k]:.7g}\n')
        o.write('*NODE FILE\nU\n'+''.join(f'*EL PRINT,ELSET=E{m}\nS\n' for m in ms)+'*END STEP\n')
    print(tag,'nodes',len(X),'el',nE,'F N',ff.sum(0).round(),flush=True)
    r=subprocess.run(['timeout','700','ccx',job],cwd=W,env=dict(os.environ,OMP_NUM_THREADS=str(p['nthr']),CCX_NPROC_EQUATION_SOLVER=str(p['nthr'])),capture_output=True,text=True)
    if r.returncode or '*ERROR' in r.stdout: print(r.stdout[-900:]); raise SystemExit(1)
    pk=np.zeros(nE); sm=np.zeros((nE,6)); cn=np.zeros(nE); vm=lambda S:np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-S[:,2])**2+(S[:,2]-S[:,0])**2)+3*(S[:,3:]**2).sum(1))
    for blk in open(job+'.dat').read().split('stresses')[1:]:
        a=np.array([l.split() for l in blk.split('\n')[2:] if len(l.split())==8],float)
        if len(a): i=a[:,0].astype(int)-1; S=a[:,2:]; np.maximum.at(pk,i,vm(S)); np.add.at(sm,i,S); np.add.at(cn,i,1)
    sm/=np.maximum(cn,1)[:,None]; net=vm(sm); res=dict(tag=tag,p=p,nodes=len(X),sec=time.time()-t0,kg_per_m_half={m:float((V[mat==m].sum())*(RC if m=='C' else RL if m in('ins','strap') else RT)*1e3/.09) for m in ms})
    # 앞판 두께 방향 평균(국부 net): x 두께 방향으로 묶음
    for m in ms: k=np.where(mat==m)[0]; res[m]=dict(netmax=float(net[k].max()),netat=cen[k[net[k].argmax()]].round().tolist(),pkmax=float(pk[k].max()),at=cen[k[pk[k].argmax()]].round().tolist())
    np.savez(W+tag+'.npz',X=X,H=H,Q=Q,mat=mat,net=net,pk=pk); json.dump(res,open(W+tag+'.json','w'),indent=1)
    for e in('.dat','.frd','.inp','.sta','.cvg','.12d'):
        if os.path.exists(job+e): os.remove(job+e)
    return res
if __name__=='__main__':
    p=dict(P); p.update(json.loads(sys.argv[1])); r=solve(p,sys.argv[2])
    for k,v in r.items():
        if k!='p': print(k,v)
