"""레일 블록 2D 평면응력(적층판은 xz 면에 놓임). 앞면 자기압은 leg_loads의 분포, 뒷면 T홈 5줄을 앵커가 당김. 1 mm 두께당."""
import gmsh,numpy as np,json,subprocess,os,sys
H=os.path.dirname(os.path.abspath(__file__)); W='/home/user/w/fea1/'
Q=json.load(open(H+'/leg_loads.json'))[1]; Fd=5.73e3   # N/mm, 가장 센 코일 단위
rows=[-640,-320,0,320,640]; h=float(sys.argv[1]) if len(sys.argv)>1 else 12
gmsh.initialize(); gmsh.option.setNumber('General.Verbosity',1); g=gmsh.model.occ
b=g.addRectangle(-1190,-800,0,400,1600); cut=[]
for z in rows: cut+=[(2,g.addRectangle(-1191,z-25,0,61,50)),(2,g.addRectangle(-1130,z-50,0,45,100,-1,8))]
g.cut([(2,b)],cut); g.synchronize()
for k,v in dict(MeshSizeMax=h,MeshSizeMin=h*.2,MeshSizeFromCurvature=20,ElementOrder=2).items(): gmsh.option.setNumber('Mesh.'+k,v)
gmsh.model.mesh.generate(2); t,x,_=gmsh.model.mesh.getNodes(); X=x.reshape(-1,3)[:,:2]; pos=np.zeros(int(t.max())+1,int); pos[t.astype(int)]=np.arange(len(t))
E=pos[gmsh.model.mesh.getElements(2)[2][0].reshape(-1,6).astype(int)]; L=pos[gmsh.model.mesh.getElements(1)[2][0].reshape(-1,3).astype(int)]; gmsh.finalize()
f=np.zeros(len(X)); w=np.array([1,1,4])/6
m=(abs(X[L][:,:,0]+790)<.01).all(1)
for l in L[m]:
    ln=np.ptp(X[l[:2],1]); f[l]+=w*ln*np.interp(X[l,1],Q['rail_z'] and np.array(Q['rail_z'])*1e3,Q['rail_p_MPa'])
f*=Fd/f.sum()
sh=(abs(X[L][:,:,0]+1130)<.01).all(1); bn=np.unique(L[sh])       # 앵커 머리가 닿는 어깨면
with open(W+'rail.inp','w') as o:
    o.write('*NODE,NSET=N\n');np.savetxt(o,np.c_[np.arange(1,len(X)+1),X,np.zeros(len(X))],fmt='%d,%.7g,%.7g,%.7g')
    o.write('*ELEMENT,TYPE=CPS6,ELSET=E\n');np.savetxt(o,np.c_[np.arange(1,len(E)+1),E+1],fmt='%d',delimiter=',')
    o.write('*MATERIAL,NAME=M\n*ELASTIC\n195000,.29\n*SOLID SECTION,ELSET=E,MATERIAL=M\n1.\n*BOUNDARY\n'+''.join(f'{i+1},1\n' for i in bn)+f'{np.argmin(abs(X[:,0]+790)+abs(X[:,1]))+1},2\n*STEP\n*STATIC\n*CLOAD\n'+''.join(f'{i+1},1,{f[i]:.6g}\n' for i in np.where(f)[0])+'*EL PRINT,ELSET=E\nS\n*NODE PRINT,NSET=N\nU,RF\n*END STEP\n')
r=subprocess.run(['ccx','rail'],cwd=W,capture_output=True,text=True); assert 'ERROR' not in r.stdout,r.stdout[-800:]
T=open(W+'rail.dat').read(); g_=lambda key,n:np.array([l.split() for l in T.split(key)[1].split('\n')[2:] if l.strip()][:n],dtype=float)
nS=0
def tab(key):
    o=[]
    for l in T.split(key)[1].split('\n')[2:]:
        if not l.strip(): break
        o.append([float(q) for q in l.split()])
    return np.array(o)
S=tab('stresses'); vm=np.sqrt(.5*((S[:,2]-S[:,3])**2+(S[:,3]-S[:,4])**2+(S[:,4]-S[:,2])**2)+3*(S[:,5:]**2).sum(1)); U=tab('displacements'); R=tab('forces')
rf=[float(R[[i for i in bn if abs(X[i,1]-z)<60],1].sum()) for z in rows]
out=dict(h=h,nodes=len(X),load_N_per_mm=Fd,vm_max=float(vm.max()),ux_front_max_mm=float(U[abs(X[:,0]+790)<.01,1].max()),row_force_MN_per_m=[abs(q)/1e3 for q in rf])
A=np.pi*36**2/4; pk=max(out['row_force_MN_per_m'])
out['anchor']=dict(bar='36 mm 고강도 강봉 1080/1230 MPa',rows=5,pitch_m=.4,force_per_bar_MN=pk*.4,stress_MPa=pk*.4e6/A,preload_MPa=.6*1230,separation_margin=.6*1230/(pk*.4e6/A),yield_margin=1080/(pk*.4e6/A))
print(json.dumps(out,ensure_ascii=False)); json.dump(out,open(W+'rail_%g.json'%h,'w'),ensure_ascii=False)
np.savez(W+'rail.npz',X=X,E=E,S=S)
