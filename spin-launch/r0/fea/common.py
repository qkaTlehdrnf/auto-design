import gmsh, numpy as np, subprocess, os
def mesh_step(step,h,_,hf=None):
    gmsh.initialize(); gmsh.option.setNumber('General.Verbosity',1); gmsh.option.setNumber('General.NumThreads',2)
    gmsh.model.occ.importShapes(step); v=gmsh.model.occ.getEntities(3)
    if len(v)>1: gmsh.model.occ.fragment(v[:1],v[1:])
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',h); gmsh.option.setNumber('Mesh.MeshSizeMin',h*.3); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',24)
    gmsh.option.setNumber('Mesh.Algorithm3D',10); gmsh.option.setNumber('Mesh.ElementOrder',2); gmsh.option.setNumber('Mesh.SecondOrderLinear',0); gmsh.option.setNumber('Mesh.HighOrderOptimize',0)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.optimize('HighOrderFastCurving') if hf else None
    t,x,_=gmsh.model.mesh.getNodes(); X=x.reshape(-1,3); idx=np.zeros(int(t.max())+1,int)
    et,eg,en=gmsh.model.mesh.getElements(3); k=list(et).index(11); e=en[k].reshape(-1,10)
    used=np.unique(e); idx[used]=np.arange(len(used)); pos=np.zeros(int(t.max())+1,int); pos[t.astype(int)]=np.arange(len(t))
    nodes=X[pos[used.astype(int)]]; el=idx[e.astype(int)]; el=el[:,[0,1,2,3,4,5,6,7,9,8]]   # gmsh -> abaqus 순서
    gmsh.finalize(); nodes=fix_jac(nodes,el)
    a=nodes[el[:,:4]]; vol=abs(np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),a[:,3]-a[:,0]))/6
    return nodes,el,vol,a.mean(1)
FC=[(0,1,2),(0,3,1),(1,3,2),(2,3,0)]      # C3D10 면 P1..P4
def fix_jac(nodes,el):
    # 뒤집힌 2차 요소만 중간절점을 직선 위치로 되돌림
    G=[(.58541020,.13819660,.13819660),(.13819660,.58541020,.13819660),(.13819660,.13819660,.58541020),(.13819660,)*3,(1,0,0),(0,1,0),(0,0,1),(0,0,0)]
    E=[(0,1),(1,2),(0,2),(0,3),(1,3),(2,3)]
    for it in range(4):
        bad=np.zeros(len(el),bool)
        for r,s,t in G:
            u=1-r-s-t; L=[u,r,s,t]; dL=np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1]],float)
            dN=[(4*L[i]-1)*dL[i] for i in range(4)]+[4*(L[a]*dL[b]+L[b]*dL[a]) for a,b in E]
            J=np.einsum('eni,nj->eij',nodes[el],np.array(dN)); bad|=np.linalg.det(J)*np.sign(np.linalg.det(np.einsum('eni,nj->eij',nodes[el[:,:4]],dL)))<=1e-6
        if not bad.any(): break
        for k,(a,b) in enumerate(E): nodes[el[bad,4+k]]=(nodes[el[bad,a]]+nodes[el[bad,b]])/2
        print('직선화 요소',bad.sum())
    return nodes
def pick_faces(nodes,el,mask,fn):
    out=[]
    for i,f in enumerate(FC):
        m=fn(nodes[el[:,f]])&mask; out+= [(e,i+1) for e in np.where(m)[0]]
    return out
def wq(v,w,q):
    i=np.argsort(v); c=np.cumsum(w[i])/w.sum(); return v[i][min(np.searchsorted(c,q),len(v)-1)]
def ccx(job,nodes,el,acs,mats,faces,pr,bc,extra_faces=(),solver='SPOOLES'):
    with open(job+'.inp','w') as f:
        f.write('*NODE,NSET=NALL\n'); np.savetxt(f,np.c_[np.arange(1,len(nodes)+1),nodes],fmt='%d,%.7g,%.7g,%.7g')
        for nm,m,_,_ in acs:
            if m.any(): f.write(f'*ELEMENT,TYPE=C3D10,ELSET={nm}\n'); i=np.where(m)[0]; np.savetxt(f,np.c_[i+1,el[i]+1],fmt='%d',delimiter=',')
        for nm,m,rho,_ in acs:
            if m.any(): f.write(f'*MATERIAL,NAME=M{nm}\n*ELASTIC\n{mats[nm][0]},{mats[nm][1]}\n*DENSITY\n{rho}\n*SOLID SECTION,ELSET={nm},MATERIAL=M{nm}\n')
        f.write('*BOUNDARY\n')
        for d,ns in bc.items(): f.write(''.join(f'{i+1},{d},{d}\n' for i in np.unique(ns)))
        f.write('*NSET,NSET=NX\n'+''.join(f'{i+1},\n' for i in np.unique(bc[1])))
        f.write('*STEP\n*STATIC,SOLVER='+solver+'\n*DLOAD\n')
        for nm,m,_,ac in acs:
            if m.any():
                v=np.array([ac[0],ac[2] if len(ac)>2 else 0.,ac[1]]); a=np.linalg.norm(v); v=v/a; f.write(f'{nm},GRAV,{a:.9g},{v[0]:.9g},{v[1]:.9g},{v[2]:.9g}\n')
        f.write(''.join(f'{e+1},P{k},{pr:.7g}\n' for e,k in faces)); f.write(''.join(f'{e+1},P{k},{q:.7g}\n' for e,k,q in extra_faces))
        f.write('*NODE FILE\nU,RF\n*EL FILE\nS\n*EL PRINT,ELSET=EA,FREQUENCY=0\n*END STEP\n'.replace('*EL PRINT,ELSET=EA,FREQUENCY=0\n',''))
    env=dict(os.environ,OMP_NUM_THREADS='2',CCX_NPROC_EQUATION_SOLVER='2')
    o=subprocess.run(['ccx',job],cwd=os.path.dirname(job),env=env,capture_output=True,text=True)
    if o.returncode or not os.path.exists(job+'.frd') or 'ERROR' in o.stdout: print(o.stdout[-1500:],o.stderr[-500:]); raise SystemExit(1)
    N=len(nodes); d={}; cur=None
    for l in open(job+'.frd'):
        if l.startswith(' -4'): cur=l.split()[1]; d[cur]=[]; continue
        if l.startswith(' -1') and cur: d[cur].append(l)
        elif l.startswith(' -3'): cur=None
    def arr(k,n): 
        a=np.zeros((N,n))
        for l in d[k]:
            i=int(l[3:13])-1; a[i]=[float(l[13+12*j:25+12*j]) for j in range(n)]
        return a
    u=arr('DISP',3); rf=arr('FORC',3); s=arr('STRESS',6)
    vmn=np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3]**2+s[:,4]**2+s[:,5]**2))
    vme=vmn[el].mean(1)         # 요소 평균
    z0=bc[3]; cz={'+X':float(rf[z0[nodes[z0,0]>0],2].sum()),'-X':float(rf[z0[nodes[z0,0]<0],2].sum())}
    for e in('.frd','.inp','.dat','.sta','.cvg','.12d'):
        if os.path.exists(job+e): os.remove(job+e)
    return dict(u=u,vmn=vmn,vm=vme,Rx=float(rf[np.unique(bc[1]),0].sum()),umax=float(np.linalg.norm(u,axis=1).max()),cutT=cz)
