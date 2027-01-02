"""배터리 팩 낙하: 명시적 유한요소 (1차 사면체, J2 소성, 바닥 벌칙 접촉). python3 drop.py
최악 자세: 1.0 m 에서 셀 위쪽 뒤 모서리로 떨어짐 (팩 무게중심이 모서리 바로 위). 덜 보수적인 점: 찢어짐은 소성 변형 0.6 에서 요소를 지움 (가정), 셀은 탄성 덩어리 (무름 1.5 GPa), 부품끼리 붙음으로 봄."""
import sys,os,math,json,time,numpy as np,numba as nb
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cad')); D=os.path.expanduser('~/w/v14/drop'); os.makedirs(D,exist_ok=True)
H=float(os.environ.get('H','1.0')); hs=float(os.environ.get('HS','1.15')); TE=float(os.environ.get('TE','2.0e-3'))
def mesh():
    import build_cad as b, cadquery as cq, gmsh
    gmsh.initialize(); gmsh.option.setNumber('General.Verbosity',1); occ=gmsh.model.occ; tags={}
    parts=[('batt_case',1),('batt_front',1),('cell_holder_1',1),('cell_holder_2',1),('charge_jack',1)]+[(f'cell_{i}',2) for i in range(1,7)]
    for n,m in parts:
        s=b.P[n]['s']; 
        if m==2:
            c=s.Center(); s=b.cylx(10.65,-159.0,-89.0,c.y,c.z).val()
        cq.exporters.export(cq.Workplane(obj=s),f'{D}/{n}.step'); tags[n]=(occ.importShapes(f'{D}/{n}.step'),m)
    allv=[v for t,_ in tags.values() for v in t]; o,mp=occ.fragment(allv,[]); occ.synchronize(); mat={}
    k=0
    for n,(t,m) in tags.items():
        for v in t:
            for q in mp[k]: mat[q[1]]=max(m,mat.get(q[1],0))
            k+=1
    for a,v in (('Mesh.MeshSizeMin',.7),('Mesh.MeshSizeMax',hs),('Mesh.Algorithm3D',10),('General.NumThreads',1),('Mesh.MeshSizeFromCurvature',0)): gmsh.option.setNumber(a,v)
    for v,m in mat.items():
        if m==2: pass
    gmsh.model.mesh.generate(3); gmsh.model.mesh.optimize('Netgen'); nt,x,_=gmsh.model.mesh.getNodes(); X=np.zeros((int(nt.max())+1,3)); X[nt]=x.reshape(-1,3); E=[];M=[]
    for v,m in mat.items():
        et,_,en=gmsh.model.mesh.getElements(3,v)
        for a,c in zip(et,en):
            if a==4: c=c.reshape(-1,4); E.append(c); M+= [m]*len(c)
    gmsh.finalize(); E=np.vstack(E).astype(int); u,inv=np.unique(E,return_inverse=True); np.savez(D+'/mesh.npz',X=X[u]*1e-3,E=inv.reshape(E.shape),M=np.array(M))
if 'mesh' in sys.argv: mesh(); sys.exit()
z=np.load(D+'/mesh.npz'); X,E,M=z['X'],z['E'],z['M']
EY=np.array([0,2.3e9,1.5e9]); NU=np.array([0,.38,.3]); RH=np.array([0,1150.,2750.]); SY=np.array([0,60e6,1e12]); HP=np.array([0,60e6,0.])
mu=EY/(2*(1+NU)); la=EY*NU/((1+NU)*(1-2*NU))
e1,e2,e3=[X[E[:,i]]-X[E[:,0]] for i in (1,2,3)]; J=np.stack([e1,e2,e3],2); V=np.linalg.det(J)/6; fl=V<0; E[fl]=E[fl][:,[0,2,1,3]]; J=np.stack([X[E[:,i]]-X[E[:,0]] for i in (1,2,3)],2); V=np.linalg.det(J)/6; ok=V>1e-16; E,M,J,V=E[ok],M[ok],J[ok],V[ok]
Ji=np.linalg.inv(J); G=np.zeros((len(E),4,3)); G[:,1:]=Ji; G[:,0]=-Ji.sum(1)
m=np.zeros(len(X)); np.add.at(m,E.ravel(),np.repeat(RH[M]*V/4,4)); mtot=m.sum(); scale=.50/mtot   # BMS·단자·구리 판 무게는 전체에 나눔
m*=scale; cg=(X*m[:,None]).sum(0)/m.sum()
# 자세: 위(+Z) 뒤(-X) +Y 모서리가 바닥(-z')으로
c=np.array([X[:,0].min(),X[:,1].max(),X[:,2].max()]); d=(c-cg)/np.linalg.norm(c-cg); t=np.array([0,0,-1.]); v=np.cross(d,t); s=np.linalg.norm(v); co=d@t; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); R=np.eye(3)+K+K@K*(1-co)/s**2
x0=(X-cg)@R.T; x0[:,2]-=x0[:,2].min(); G=G@R.T
hmin=1/np.sqrt((G**2).sum(2)).max(1); cs=np.sqrt((la+2*mu)[M]/(RH*scale)[M]); dts=hmin/cs; dt0=np.percentile(dts,2); ms=np.maximum(1,(dt0/dts)**2); ma=np.zeros(len(X)); np.add.at(ma,E.ravel(),np.repeat(RH[M]*scale*V/4*(ms-1),4)); m=m+ma; dt=.38*dt0
print('절점',len(X),'요소',len(E),'질량 g',round(m.sum()*1e3),'늘린 질량 %',round(ma.sum()/m.sum()*100,2),'dt',dt,'걸음',int(TE/dt),flush=True)
# 병렬 조립용 색 대신 절점별 이음표
ord_=np.argsort(E.ravel(),kind='stable'); ptr=np.searchsorted(E.ravel()[ord_],np.arange(len(X)+1))
import ctypes,subprocess
subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',D+'/k.so',os.path.join('/mnt/project-files/vacuum/fea','drop_kernel.c'),'-lm'],check=True); lib=ctypes.CDLL(D+'/k.so')
def run(x0,E,M,G,V,m,mu,la,SY,HP,ord_,ptr,dt,ns,v0,kc,mf,out):
    ne,nn=len(E),len(x0); u=np.zeros((nn,3)); v=np.zeros((nn,3)); v[:,2]=-v0; ep=np.zeros(ne); vmx=np.zeros(ne); pmx=np.zeros(ne)
    A=lambda a,t:np.ascontiguousarray(a,dtype=t); keep=[A(E,np.int32),A(M,np.int32),A(ord_,np.int32),A(ptr,np.int32)]; P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    X0=A(x0,float); GG=A(G,float); f=ctypes.c_double
    lib.run(ne,nn,ns,P(X0),*[P(k) for k in keep],P(GG),P(V),P(m),P(mu),P(la),P(SY),P(HP),f(dt),f(kc),f(mf),P(u),P(v),P(ep),P(vmx),P(pmx),P(out)); return u,v,ep,vmx,pmx
ns=int(TE/dt); out=np.zeros((ns//200+1,3)); t0=time.time(); v0=math.sqrt(2*9.81*H)
if 'test' in sys.argv: ns=400
u,v,ep,vmx,pmx=run(x0,E,M,G,V,m,mu,la,SY,HP,ord_,ptr,dt,ns,v0,.15/dt**2,.3,out); print('초',round(time.time()-t0))
cen=X[E].mean(1)*1e3; pl=M==1; dead=ep>=9; alive=pl&~dead; i=np.argsort(-ep*alive); cell=[]
for cz in (115.0,138.8):
    for cy in (-23.3,0,23.3):
        q=(M==2)&(np.hypot(cen[:,1]-cy,cen[:,2]-cz)<10.7); cell.append(dict(y=cy,z=cz,최대응력MPa=round(float(np.percentile(vmx[q],99.9)/1e6),1)))
uu=u@R; U0=np.zeros(3)
res=dict(높이m=H,충돌속도=round(v0,2),요소=len(E),최대접촉력N=round(out[:,1].max()),되튐속도=round(float((v[:,2]*m).sum()/m.sum()),2),
 PCABS_최대소성변형=round(float(ep[alive].max()),3),찢어진부피mm3=round(float(V[dead].sum()*1e9),2),찢어진범위mm=[[round(float(q),1) for q in cen[dead].min(0)],[round(float(q),1) for q in cen[dead].max(0)]] if dead.any() else None,PCABS_소성20퍼센트넘는부피mm3=round(float(V[pl&(ep>.2)].sum()*1e9),2),PCABS_소성5퍼센트넘는부피mm3=round(float(V[pl&(ep>.05)].sum()*1e9),1),
 심한곳=[[round(float(ep[j]),3)]+[round(float(c),1) for c in cen[j]] for j in i[:5]],셀=cell)
print(json.dumps(res,ensure_ascii=False))
if 'test' not in sys.argv:
    np.savez(D+'/res.npz',u=u,ep=ep,vmx=vmx,x0=x0,out=out,E=E,M=M); json.dump(dict(res,힘기록=out[::3].tolist()),open('/root/w/v14/drop.json','w'),ensure_ascii=False)
