"""gmsh 로 STEP 을 2차 사면체(또는 2차 삼각 쉘)로 나누고 CalculiX 입력을 쓴다. 단위 mm, N, MPa, t, s."""
import gmsh,numpy as np,subprocess,os
def mesh(steps,size,out,refine=None,dim=3,fuse=True,sb=None):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',4); gmsh.model.add('m')
    vs=[]
    for s in steps: vs.append(gmsh.model.occ.importShapes(s))
    if len(vs)>1: gmsh.model.occ.fragment(vs[0],[x for v in vs[1:] for x in v])
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',size); gmsh.option.setNumber('Mesh.MeshSizeMin',size/4); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',14); gmsh.option.setNumber('Mesh.Algorithm3D',1)
    if refine:
        (cx,cy,cz,R,h)=refine; f=gmsh.model.mesh.field; b=f.add('Ball'); [f.setNumber(b,k,v) for k,v in dict(XCenter=cx,YCenter=cy,ZCenter=cz,Radius=R,VIn=h,VOut=size,Thickness=R*.5).items()]; f.setAsBackgroundMesh(b)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); gmsh.option.setNumber('Mesh.HighOrderOptimize',1)
    try: pass
    except Exception: pass
    t,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); E={}
    for d,tag in gmsh.model.getEntities(3):
        ty,el,nn=gmsh.model.mesh.getElements(3,tag)
        for a,b,c in zip(ty,el,nn):
            if a==11: E[tag]=(b,c.reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]])
    # 뒤집힌 2차 요소는 가운데 점을 곧게 폄 (적분점 4 + 꼭짓점에서 야코비안 검사)
    ix=np.full(int(t.max())+1,-1); ix[t.astype(int)]=np.arange(len(t)); al=np.vstack([ix[c.astype(int)] for _,c in E.values()]); a_,b_=.1381966,.5854102
    PT=[(b_,a_,a_,a_),(a_,b_,a_,a_),(a_,a_,b_,a_),(a_,a_,a_,b_),(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)]; ed=[(0,1),(1,2),(2,0),(0,3),(1,3),(2,3)]; G=np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1]],float)
    for it in range(8):
        bad=np.zeros(len(al),bool); ref=np.abs(np.linalg.det(np.einsum('eni,nj->eij',X[al[:,:4]],G)))
        for L in PT:
            dN=np.array([(4*L[i]-1)*G[i] for i in range(4)]+[4*(L[i]*G[j]+L[j]*G[i]) for i,j in ed]); bad|=np.linalg.det(np.einsum('eni,nj->eij',X[al],dN))<.05*ref
        if not bad.any(): break
        for q,(i,j) in enumerate(ed): X[al[bad,4+q]]=(X[al[bad,i]]+X[al[bad,j]])/2
    print('straightened left',int(bad.sum()),'iter',it,flush=True)
    com={tag:gmsh.model.occ.getCenterOfMass(3,tag) for _,tag in gmsh.model.getEntities(3)}; vol={tag:gmsh.model.occ.getMass(3,tag) for _,tag in gmsh.model.getEntities(3)}
    gmsh.finalize(); idm=dict(zip(t.astype(int),range(len(t)))); return t.astype(int),X,E,com,vol
def wr(f,ids,fmt='%d'):
    ids=list(ids)
    for i in range(0,len(ids),12): f.write(','.join(fmt%x for x in ids[i:i+12])+',\n')
def head(f,t,X,E):
    f.write('*NODE,NSET=NALL\n'); np.savetxt(f,np.c_[t,X],fmt='%d,%.6g,%.6g,%.6g')
    for k,(e,c) in E.items():
        f.write(f'*ELEMENT,TYPE=C3D10,ELSET=E{k}\n'); np.savetxt(f,np.c_[e,c],fmt='%d')  if False else f.write('\n'.join(','.join(map(str,r)) for r in np.c_[e,c].astype(int))+'\n')
def solve(job,threads=2):
    env=dict(os.environ,OMP_NUM_THREADS=str(threads),CCX_NPROC_STIFFNESS=str(threads)); r=subprocess.run(['ccx',job],capture_output=True,text=True,env=env); open(job+'.log','w').write(r.stdout+r.stderr); return 'Job finished' in r.stdout
def frd(job):
    """단계별 (이름, {노드: 값}) 읽기"""
    R=[];cur=None
    for l in open(job+'.frd'):
        if l.startswith('  100C'): step=l
        if l.startswith(' -4'): cur=(l[5:13].strip(),[],[]); R.append(cur)
        elif l.startswith(' -1') and cur: cur[1].append(int(l[3:13])); cur[2].append([float(l[13+12*i:25+12*i]) for i in range((len(l.rstrip('\n'))-13)//12)])
        elif l.startswith(' -3'): cur=None
    return [(a,np.array(b),np.array(c)) for a,b,c in R]
def vm(S): a,b,c,d,e,f=S.T[:6]; return np.sqrt(.5*((a-b)**2+(b-c)**2+(c-a)**2)+3*(d*d+e*e+f*f))
