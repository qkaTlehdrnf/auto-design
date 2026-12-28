"""중앙 인장 링크(유리섬유 고리 + 핀 + 클레비스) 1/4 모델, 고리-핀 접촉. mm N MPa. x=당기는 방향, y=핀 축, z=고리 두께 방향."""
import gmsh,numpy as np,json,sys,subprocess,os
W='/home/user/w/r3s/'
P=dict(rp=17.,t=10.,w=40.,Lh=80.,tc=16.,ro=40.,gap=1.,F=320e3,h=3.,nthr=1,slot=30.)
def solve(p,tag):
    rp,t,ro=p['rp'],p['t'],p['ro']; g=gmsh; g.initialize(); g.option.setNumber('General.Verbosity',1); o=g.model.occ
    big=o.addRectangle(-90,0,0,90+p['Lh'],60)
    a=[o.addDisk(0,0,0,r,r) for r in(rp,rp+t,ro)]; leg=o.addRectangle(0,rp,0,p['Lh'],t); body=o.addRectangle(-90,0,0,90,ro)
    o.fragment([(2,big)],[(2,i) for i in a+[leg,body]]); o.synchronize()
    r=o.addRectangle(-90,0,0,90+p['Lh'],60); o.intersect([e for e in g.model.getEntities(2) if e[1]!=r],[(2,r)]); o.synchronize()
    for k,v in dict(MeshSizeMax=p['h'],MeshSizeMin=p['h']*.5,RecombineAll=1,RecombinationAlgorithm=1,Algorithm=8,ElementOrder=2,SecondOrderIncomplete=1).items(): g.option.setNumber('Mesh.'+k,v)
    g.model.mesh.generate(2); tg,x,_=g.model.mesh.getNodes(); N=x.reshape(-1,3)[:,:2]; pos=np.zeros(int(tg.max())+1,int); pos[tg.astype(int)]=range(len(tg)); E=[]
    et,_,en=g.model.mesh.getElements(2)
    for k,e in zip(et,en): E+=[pos[q.astype(int)] for q in e.reshape(-1,{16:8,9:6}[k])]
    g.finalize(); c=np.array([N[e[:4 if len(e)==8 else 3]].mean(0) for e in E]); rr=np.hypot(*c.T)
    lay=[]; ys=[0.]
    for T,n,k in((p['w']/2,4,'A'),(p['gap'],1,'G'),(p['tc'],3,'C')):
        for _ in range(n): ys.append(ys[-1]+T/n); lay.append(k)
    n2=len(N); M=2*(len(lay)+1)*n2; nid=lambda k,h,i:(2*k+h)*n2+i; H=[];Q=[];mh=[];mq=[];cs=[];cm=[]
    for k,l in enumerate(lay):
        for j,e in enumerate(E):
            pin=rr[j]<rp
            if pin: m='pin'
            elif l=='A': 
                if c[j,0]<0 and rr[j]<rp+t: m='arc'
                elif c[j,0]>0 and rp<c[j,1]<rp+t: m='leg'
                else: continue
            elif l=='C' and (rr[j]<ro or (c[j,0]<0 and c[j,1]<ro)): m='clev'
            else: continue
            of=M if m in('arc','leg') else 0
            nc=4 if len(e)==8 else 3; q=e[:nc]; s=e[nc:]; P2=N[q]; ar=np.sum(P2[:,0]*np.roll(P2[:,1],-1)-np.roll(P2[:,0],-1)*P2[:,1])
            if ar>0: q=q[::-1]; s=s[::-1]; s=np.r_[s[1:],s[:1]]
            a_=np.r_[nid(k,0,q),nid(k+1,0,q),nid(k,0,s),nid(k+1,0,s),nid(k,1,q)]+of; (H if nc==4 else Q).append(a_); (mh if nc==4 else mq).append(m)
            if l=='A' and m in('arc','pin'):
                for i in range(nc):
                    u,v=N[q[i]],N[q[(i+1)%nc]]
                    if abs(np.hypot(*u)-rp)<.01 and abs(np.hypot(*v)-rp)<.01 and (u[0]+v[0])<0: (cs if m=='arc' else cm).append((nc,(len(H) if nc==4 else len(Q))-1,3+i))
    X=np.zeros((2*M,3))
    for k in range(len(lay)+1):
        for of in(0,M):
            X[of+2*k*n2:of+(2*k+1)*n2]=np.c_[N[:,0],np.full(n2,ys[k]),N[:,1]]
            if k<len(lay): X[of+(2*k+1)*n2:of+(2*k+2)*n2]=np.c_[N[:,0],np.full(n2,(ys[k]+ys[k+1])/2),N[:,1]]
    H=np.array(H,int).reshape(-1,20);Q=np.array(Q,int).reshape(-1,15);u=np.unique(np.r_[H.ravel(),Q.ravel()]);mp=np.zeros(len(X),int);mp[u]=range(len(u)); lp=u>=M; X=X[u];H=mp[H];Q=mp[Q];nh=len(H);mat=np.array(mh+mq); nE=len(mat); job=W+tag
    with open(job+'.inp','w') as o:
        o.write('*NODE,NSET=NALL\n'); np.savetxt(o,np.c_[np.arange(1,len(X)+1),X],fmt='%d,%.8g,%.8g,%.8g')
        for m in np.unique(mat):
            for ty,A,of in(('C3D20',H,0),('C3D15',Q,nh)):
                i=np.where(mat[of:of+len(A)]==m)[0]
                if len(i):
                    o.write(f'*ELEMENT,TYPE={ty},ELSET=E{m}\n')
                    for b in np.c_[i+of+1,A[i]+1]: b=list(map(str,b)); o.write(','.join(b[:12])+(',\n'+','.join(b[12:]) if len(b)>12 else '')+'\n')
        o.write('*MATERIAL,NAME=TI\n*ELASTIC\n114000.,.34\n*MATERIAL,NAME=GF\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n14000.,50000.,14000.,.078,.35,.28,5000.,5000.,\n5000.\n')
        # 원통 좌표: 1=반지름,2=접선(섬유),3=축. 다리: 섬유=x -> 2축을 x로
        o.write('*ORIENTATION,NAME=OC,SYSTEM=CYLINDRICAL\n0.,0.,0.,0.,1.,0.\n*ORIENTATION,NAME=OL\n0.,0.,1.,1.,0.,0.\n')
        o.write('*SOLID SECTION,ELSET=Epin,MATERIAL=TI\n*SOLID SECTION,ELSET=Eclev,MATERIAL=TI\n*SOLID SECTION,ELSET=Earc,MATERIAL=GF,ORIENTATION=OC\n*SOLID SECTION,ELSET=Eleg,MATERIAL=GF,ORIENTATION=OL\n')
        for nm,S_ in(('SL',cs),('MA',cm)): o.write(f'*SURFACE,NAME={nm},TYPE=ELEMENT\n'+''.join(f'{i+1+(0 if nc==4 else nh)},S{f}\n' for nc,i,f in S_))
        o.write('*SURFACE INTERACTION,NAME=I1\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n1.e6\n*CONTACT PAIR,INTERACTION=I1,TYPE=SURFACE TO SURFACE\nSL,MA\n*BOUNDARY\n')
        wr=lambda n,d:o.write(''.join(f'{i+1},{d},{d}\n' for i in n)); wr(np.where(abs(X[:,1])<1e-6)[0],2); wr(np.where(abs(X[:,2])<1e-6)[0],3); wr(np.where((X[:,0]<-89.99))[0],1)
        e=np.where((abs(X[:,0]-p['Lh'])<1e-6)&lp)[0]; sg=p['F']/(2*t*p['w'])
        d=sg*(p['Lh']/50000.)+.35*p['F']/320e3
        o.write('*STEP,INC=60\n*STATIC,SOLVER=SPOOLES\n.25,1.,1e-4,.5\n*DLOAD\n')
        for i in range(nE):
            if mat[i]=='leg':
                A=H[i][:8] if i<nh else Q[i-nh][:6]; n=len(A)//2
                for f in range(n):
                    if abs(X[A[f],0]-p['Lh'])<1e-6 and abs(X[A[(f+1)%n],0]-p['Lh'])<1e-6: o.write(f'{i+1},P{3+f},{-sg:.6g}\n')
        o.write('*NODE FILE\nU\n'+''.join(f'*EL PRINT,ELSET=E{m},FREQUENCY=99\nS\n' for m in np.unique(mat))+'*END STEP\n')
    print(tag,'nodes',len(X),'contact',len(cs),len(cm),flush=True)
    r=subprocess.run(['timeout','700','ccx',job],cwd=W,env=dict(os.environ,OMP_NUM_THREADS=str(p['nthr'])),capture_output=True,text=True)
    if r.returncode or '*ERROR' in r.stdout: print(r.stdout[-900:]); raise SystemExit(1)
    out=dict(tag=tag,p=p,nodes=len(X),leg_avg_MPa=sg); D=open(job+'.dat').read().split('stresses')[1:]; cy=np.r_[X[H[:,:8]].mean(1),X[Q[:,:6]].mean(1)]
    acc={}
    for blk in D:
        for l in blk.split('\n')[2:]:
            q=l.split()
            if len(q)>=8: acc.setdefault(int(q[0])-1,{})[int(q[1])]=[float(a) for a in q[2:8]]
    pk=np.zeros(nE)
    for m in np.unique(mat):
        ii=np.where(mat==m)[0]; S_=np.concatenate([np.array(list(acc[i].values())) for i in ii]); ow=np.concatenate([[i]*len(acc[i]) for i in ii]); vm=np.sqrt(.5*((S_[:,0]-S_[:,1])**2+(S_[:,1]-S_[:,2])**2+(S_[:,2]-S_[:,0])**2)+3*(S_[:,3:]**2).sum(1))
        if m in('pin','clev'): out[m]=dict(pk=float(vm.max()),at=cy[ow[vm.argmax()]].round(1).tolist(),p999=float(np.quantile(vm,.999)))
        else:   # 섬유 방향 응력(전역 좌표 성분에서 변환)
            C=cy[ow]
            f=S_[:,1]; rad=S_[:,0]   # ccx는 방향이 지정된 요소 응력을 국부 좌표로 출력: 1=두께, 2=섬유, 3=폭
            out[m]=dict(fibre_max=float(f.max()),at=C[f.argmax()].round(1).tolist(),radial_min=float(rad.min()),radial_max=float(rad.max()))
        np.maximum.at(pk,ow,vm)
    np.savez(W+tag+'.npz',X=X,H=H,Q=Q,mat=mat,net=pk,pk=pk); json.dump(out,open(W+tag+'.json','w'),indent=1); return out
if __name__=='__main__':
    p=dict(P); p.update(json.loads(sys.argv[1])); r=solve(p,sys.argv[2]); print(json.dumps({k:v for k,v in r.items() if k!='p'},indent=0))
