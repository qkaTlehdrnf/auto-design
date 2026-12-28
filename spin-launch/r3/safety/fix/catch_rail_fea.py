"""받침 레일 한 칸(400 mm, 주기 대칭)의 3D 응력. 좌표 s,y,c. 하중: 옆 성분 qx kN/m -> 법선 qx/0.6488, 마찰 mu"""
import gmsh,numpy as np,subprocess,sys,os
def run(tr,w,qx,mu,tag,h=14.,hw=125.,by=240.,pitch=400.,free=False):
    os.makedirs('/tmp/c_'+tag,exist_ok=True);os.chdir('/tmp/c_'+tag)
    g=gmsh;g.initialize();g.option.setNumber('General.Terminal',0);o=g.model.occ
    bar=o.addBox(-140,-pitch/2,0,280,pitch,tr); bx=o.addBox(-hw+15,-by/2,tr,2*hw,by,1032); inn=o.addBox(-hw+15+w,-by/2+w,tr,2*hw-2*w,by-2*w,1032)
    bx=o.cut([(3,bx)],[(3,inn)])[0]; v=o.fuse([(3,bar)],bx)[0]; o.synchronize()
    g.option.setNumber('Mesh.MeshSizeMax',h);g.option.setNumber('Mesh.MeshSizeMin',h*.6);g.option.setNumber('Mesh.ElementOrder',2);g.option.setNumber('Mesh.Algorithm3D',10);g.option.setNumber('General.NumThreads',4)
    fa=[q[1] for q in g.model.getEntitiesInBoundingBox(-141,-pitch/2-.1,-1,141,-pitch/2+.1,tr+1,2)];fb=[q[1] for q in g.model.getEntitiesInBoundingBox(-141,pitch/2-.1,-1,141,pitch/2+.1,tr+1,2)];g.model.mesh.setPeriodic(2,fb,fa,[1,0,0,0,0,1,0,pitch,0,0,1,0,0,0,0,1])
    # 거칠게: 기둥 멀리
    g.model.mesh.field.add('MathEval',1);g.model.mesh.field.setString(1,'F',f'{h}+Max(0,z-250)*0.03');g.model.mesh.field.setAsBackgroundMesh(1)
    g.model.mesh.generate(3);t,x,_=g.model.mesh.getNodes();x=x.reshape(-1,3);idx=np.zeros(int(t.max())+1,int);idx[t.astype(int)]=np.arange(1,len(t)+1)
    et,_,en=g.model.mesh.getElements(3);T=idx[en[0].astype(int)].reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]
    et2,_,e2=g.model.mesh.getElements(2);S=idx[e2[0].astype(int)].reshape(-1,6);g.finalize()
    X=x; f=np.zeros((len(X)+1,3)); N=qx/.6488*pitch/1e3*1e3 # N (kN/m*mm=N)
    m=np.all(np.abs(X[S-1][:,:,2])<1e-6,1); s0=X[S-1].mean(1)[:,0]; m&=(s0>-91)&(s0<139.9); Sf=S[m]
    P=X[Sf[:,:3]-1];A=.5*np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);p=N/A.sum()
    for k in (3,4,5): np.add.at(f,Sf[:,k],np.outer(A*p/3,[0,mu,1.]))
    with open('m.inp','w') as F:
        F.write('*NODE,NSET=NA\n');[F.write('%d,%.5f,%.5f,%.5f\n'%(i+1,*q)) for i,q in enumerate(X)]
        F.write('*ELEMENT,TYPE=C3D10,ELSET=E\n');[F.write('%d,'%(i+1)+','.join(map(str,q))+'\n') for i,q in enumerate(T)]
        fix=np.where(X[:,2]>tr+1031.9)[0]+1; sy=np.where(np.abs(np.abs(X[:,1])-pitch/2)<1e-5)[0]+1
        F.write('*NSET,NSET=FX\n'+'\n'.join('%d,'%i for i in fix)+'\n')
        F.write('*MATERIAL,NAME=S\n*ELASTIC\n205000,.3\n*SOLID SECTION,ELSET=E,MATERIAL=S\n')
        lo={tuple(np.round(X[i-1][[0,2]],3)):i for i in sy if X[i-1,1]<0}
        F.write('*EQUATION\n')
        for i in sy:
            if X[i-1,1]>0:
                j=lo[tuple(np.round(X[i-1][[0,2]],3))]
                for k in (1,2,3): F.write('2\n%d,%d,1.,%d,%d,-1.\n'%(i,k,j,k))
        F.write('*STEP\n*STATIC\n*BOUNDARY\nFX,1,3\n')
        F.write('*CLOAD\n');[F.write('%d,%d,%.5g\n'%(i,j+1,f[i,j])) for i in np.where(np.abs(f).sum(1)>0)[0] for j in range(3) if f[i,j]]
        F.write('*NODE PRINT,NSET=NA\nU\n*EL PRINT,ELSET=E,POSITION=INTEGRATION POINTS\nS\n*END STEP\n')
    subprocess.run(['ccx','m'],stdout=open('log','w'),env=dict(os.environ,OMP_NUM_THREADS='4'))
    U=[];St=[];sec=0
    for l in open('m.dat'):
        if 'displacements' in l: sec=1;continue
        if 'stresses' in l: sec=2;continue
        q=l.split()
        if sec==1 and len(q)==4: U.append([float(a) for a in q])
        elif sec==2 and len(q)==8: St.append([float(a) for a in q])
    U=np.array(U);St=np.array(St);e=St[:,0].astype(int);s=St[:,2:]
    vm=np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3:]**2).sum(1)); C=X[T[:,:4]-1].mean(1)
    ev=np.zeros(len(T)+1);np.maximum.at(ev,e,vm);ev=ev[1:]
    bm=C[:,2]<tr; vol=np.abs(np.einsum('ij,ij->i',np.cross(X[T[:,1]-1]-X[T[:,0]-1],X[T[:,2]-1]-X[T[:,0]-1]),X[T[:,3]-1]-X[T[:,0]-1]))/6
    def q99(mm):
        i=np.argsort(ev[mm])[::-1];c=np.cumsum(vol[mm][i])/vol[mm].sum();return ev[mm][i][np.searchsorted(c,.01)],ev[mm].max(),C[mm][i[0]].round()
    mid=(C[:,2]>tr+200)&(C[:,2]<tr+900); near=(C[:,2]>tr)&(C[:,2]<tr+200)
    print(tag,'N/기둥 MN',round(N/1e6,2),'nodes',len(X),'umax',np.abs(U[:,1:]).max().round(2),'| 레일 1%%/최대 %.0f/%.0f'%q99(bm)[:2],q99(bm)[2],'| 기둥 위 %.0f/%.0f'%q99(near)[:2],q99(near)[2],'| 기둥 가운데 %.0f/%.0f'%q99(mid)[:2],flush=True)
if __name__=='__main__':
    a=sys.argv; run(float(a[1]),float(a[2]),float(a[3]),float(a[4]),a[5],h=float(a[6]) if len(a)>6 else 16.)
