"""물통 메시 해석. python feat.py <폴더> <경우 A|B|C> [요소 크기]  A 바닥에 놓임, B 두 손으로 수평, C 앞 손잡이만 잡아 세로로 매달림 (물 6.1 L 가득)"""
import math,gmsh,numpy as np,subprocess,sys,os
ZT=float(os.environ.get('ZT','842')); LV=ZT-9; K=math.tan(math.radians(.5))
BY=float(os.environ.get('BY','9.5')); BZ=float(os.environ.get('BZ','828.5'))
D,CS=sys.argv[1:3]; h=float(sys.argv[3]) if len(sys.argv)>3 else 7.
wd=f'fea_{D}_{CS}'; os.makedirs(wd,exist_ok=True)
import cadquery as cq
_b=cq.importers.importStep(f'{D}/tank_body.step').val(); _c=lambda r,x,y,a,b_: cq.Solid.makeCylinder(r,b_-a,cq.Vector(x,y,a))
_b=_b.fuse(_c(33,101,390,ZT-9.5,ZT-7)).fuse(_c(17,42,308,ZT-4.5,ZT-1.8)); cq.exporters.export(cq.Workplane().add(_b),f'{wd}/b.step')
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.occ.importShapes(f'{wd}/b.step'); gmsh.model.occ.synchronize()
o=gmsh.option.setNumber; o('Mesh.MeshSizeMax',h); o('Mesh.MeshSizeMin',1.6); o('Mesh.MeshSizeFromCurvature',10); o('Mesh.ElementOrder',2); o('Mesh.Algorithm3D',1); o('General.NumThreads',1); o('Mesh.HighOrderOptimize',0); o('Mesh.SecondOrderLinear',1)
F_=gmsh.model.mesh.field; ids=[]
for bx,sz in(((15,150,338,370,690,850),4.),((20,66,284,332,828,846),2.2),((15,150,540,566,770,800),4.),((64,96,292,324,834,846),2.5)):
    k=F_.add('Box'); ids.append(k); F_.setNumber(k,'VIn',sz); F_.setNumber(k,'VOut',h); F_.setNumber(k,'Thickness',10)
    for nm,q in zip(('XMin','XMax','YMin','YMax','ZMin','ZMax'),bx): F_.setNumber(k,nm,q)
k=F_.add('Min'); F_.setNumbers(k,'FieldsList',ids); F_.setAsBackgroundMesh(k)
gmsh.model.mesh.generate(3)
nt,nc,_=gmsh.model.mesh.getNodes(); P=np.zeros((int(nt.max())+1,3)); P[nt.astype(int)]=nc.reshape(-1,3)
et,en=gmsh.model.mesh.getElementsByType(11); ZT=float(os.environ.get('ZT','842')); LV=ZT-9; K=math.tan(math.radians(.5))
E=en.reshape(-1,10).astype(int); E=E[:,[0,1,2,3,4,5,6,7,9,8]]
gmsh.finalize(); print('절점',len(nt),'요소',len(E))
F=[(0,1,2),(0,3,1),(1,3,2),(2,3,0)]           # C3D10 면 1..4
fs=np.concatenate([np.sort(E[:,f],1) for f in F]); ne=len(E); _,ix,ct=np.unique(fs,axis=0,return_index=True,return_counts=True); ix=ix[ct==1]
el,fa=ix%ne,ix//ne; tri=np.array([E[e][list(F[f])] for e,f in zip(el,fa)]); c=P[tri].mean(1); n=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]); A=np.linalg.norm(n,axis=1)/2; n/=2*A[:,None]
opp=P[E[el].copy()][:,:4].mean(1); s=np.sign(((c-opp)*n).sum(1)); n*=s[:,None]
q=c+.9*n; x,y,z=q.T; dd=np.abs(z-792)*K; band=(z>787)&(z<797); r=np.hypot(x-300,z-np.where(y>49.5,538,530)); R=np.where(y>353.5,293.0,np.where(y>49.5,291.6,247.5))
ins=(x>20.5+dd)&(x<145-np.where(z>792,dd,0))&(y>np.where(z<792,dd,0))&(y<560-dd)&(z>695)&(z<ZT)&~((x>30)&(x<42)&(y>52)&(y<254)&(z<698))&~((y<50)&(y>50-dd)&(r<291.6))&~((x<24.0)&(y>296)&(z>ZT-24)&(z<ZT-10.5))&~((x<24.0)&(y>335)&(z>ZT-24))&~((x<23.4)&(y>297)&(y<334)&(z>833))&~((y<17)&(z>823))&(r>R)&~((x>29)&(x<138)&(y<41.8)&(z>799))&~((x>41)&(x<123)&(y>537)&(z>805)&(z<ZT-2.5))
# 바깥 골 (물결 리브의 바깥면) 은 안쪽이 아님
bx=(c[:,0]<20.5+6.2)&(c[:,1]>45)&(n[:,0]<-.02)|(c[:,1]>560-3.6)&(n[:,1]>.02); ins&=~bx; ins&=~((c[:,2]>LV+.6)&(n[:,2]>.2)); ins&=~((c[:,2]>ZT-7.1)&(n[:,2]>-.2)&((np.hypot(c[:,0]-101,c[:,1]-390)<39.6)|(np.hypot(c[:,0]-42,c[:,1]-308)<19.7)|((c[:,0]>101)&(abs(c[:,1]-390)<25))))
g=9.81e-6
if CS=='C':
    G=np.array([0,267.,-59.]); G/=np.linalg.norm(G); gx,gy,gz=np.meshgrid(np.arange(23,143,4),np.arange(3,558,4),np.arange(698,ZT-2,4)); q_=np.c_[gx.ravel(),gy.ravel(),gz.ravel()]; rr=np.hypot(q_[:,0]-300,q_[:,2]-538); q_=q_[(rr>295.4)&~((q_[:,1]<43)&(q_[:,2]>798))&~((q_[:,1]>536)&(q_[:,2]>804)&(q_[:,0]>40)&(q_[:,0]<124))]; sd=np.sort(q_@G)[::-1]; lev=sd[int((6.44e6 if ZT>840 else 6.26e6)/64)]; print('공기 끝',lev.round(1)); pr=np.maximum(0,g*(c@G-lev))      # 매달리면 물은 뒤로, 공기는 앞 위에
else: pr=np.where(c[:,2]<LV,g*(LV-c[:,2]),0)
pr=np.where(ins,pr,0); tot=-(pr*A)[:,None]*-n; tot=tot.sum(0); print('물 하중 N',tot.round(1),'젖은 면 cm2',round(A[pr>0].sum()/100))
N=np.arange(len(P)); used=np.zeros(len(P),bool); used[E.ravel()]=1
if CS=='A': fix=used&(P[:,2]<695.05); B=[(fix,3,3)]; k=np.where(used&(P[:,2]<695.05))[0]; B+=[(np.isin(N,k[[np.argmin(P[k,1])]]),1,2),(np.isin(N,k[[np.argmax(P[k,1])]]),1,1)]
else:
    bar=used&(abs(P[:,1]-BY)<.05)&(abs(P[:,2]-833.8)<1.3)&(P[:,0]>45)&(P[:,0]<125) if CS=='C' else used&(abs(P[:,2]-BZ)<.05)&(P[:,1]<BY)&(P[:,0]>45)&(P[:,0]<125)
    if CS=='D': bar=used&(P[:,1]<BY+.05)&(P[:,2]>BZ-.05)&(P[:,0]>45)&(P[:,0]<125)      # 손이 막대를 꽉 쥐고 수평으로 버팀 (손목)
    B=[(bar,1,3)]
    if CS=='B': B.append((used&(abs(P[:,2]-(ZT-2.5))<.05)&(P[:,1]>541)&(P[:,0]>52)&(P[:,0]<112),1,3))
print('잡은 절점',[int(b[0].sum()) for b in B])
Eo=float(os.environ.get('EM','1300'))
with open(f'{wd}/t.inp','w') as f:
    f.write('*NODE,NSET=NA\n'+''.join(f'{i},{P[i,0]:.4f},{P[i,1]:.4f},{P[i,2]:.4f}\n' for i in N[used]))
    f.write('*ELEMENT,TYPE=C3D10,ELSET=EA\n'+''.join(f'{i+1},'+','.join(map(str,e))+'\n' for i,e in enumerate(E)))
    f.write(f'*MATERIAL,NAME=PP\n*ELASTIC\n{Eo},.4\n*DENSITY\n.905e-9\n*SOLID SECTION,ELSET=EA,MATERIAL=PP\n*BOUNDARY\n')
    for m,a,b in B: f.write(''.join(f'{i},{a},{b}\n' for i in N[m]))
    f.write('*STEP\n*STATIC,SOLVER=PASTIX\n' if 0 else '*STEP\n*STATIC\n'); f.write('*DLOAD\n'+''.join(f'{e+1},P{k+1},{p:.4e}\n' for e,k,p in zip(el,fa,pr) if p>0))
    f.write('EA,GRAV,9810.,'+(f'0,{G[1]:.5f},{G[2]:.5f}' if CS=='C' else '0,0,-1')+'\n*NODE FILE\nU\n*EL FILE\nS\n*NODE PRINT,NSET=NA\nU\n*END STEP\n')
subprocess.run(['ccx','t'],cwd=wd,env={**os.environ,'OMP_NUM_THREADS':'2'},stdout=open(f'{wd}/log','w'))
U=np.zeros_like(P); St=np.zeros((len(P),6)); m=0
for l in open(f'{wd}/t.frd'):
    if l[:3]==' -4': m=1 if 'DISP' in l else 2 if 'STRESS' in l else 0
    elif l[:3]==' -1' and m: 
        i=int(l[3:13]); v=[float(l[13+12*k:25+12*k]) for k in range((len(l.rstrip())-13)//12)]
        if m==1: U[i]=v[:3]
        else: St[i]=v
a,b,d,e,f_,g_=St.T; vm=np.sqrt(((a-b)**2+(b-d)**2+(d-a)**2)/2+3*(e*e+f_*f_+g_*g_))
np.savez(f'{wd}/r.npz',P=P,U=U,vm=vm,tri=tri,n=n)
def rep(nm,m): 
    m=m&used; 
    if m.any(): print(f'  {nm}: 휨 최대 {np.linalg.norm(U[m],axis=1).max():.2f}, 응력 99.9% {np.percentile(vm[m],99.9):.1f} 최대 {vm[m].max():.1f} MPa')
X,Y,Z=P.T
rep('전체',used); L=used&(X<23.2); print('  왼벽 바깥으로',round(-U[L,0].min(),2)); print('  곡면벽 드럼 쪽 (+x-z)',round(max(0,((U[:,0]*(300-X)+U[:,2]*(538-Z))/np.hypot(300-X,538-Z))[used&(np.hypot(X-300,Z-538)<295)&(Y>52)].max()),2)); print('  뒤벽',round(U[used&(Y>556),1].max(),2),'윗판',round(U[used&(Z>ZT-3),2].max(),2),round(U[used&(Z>ZT-3),2].min(),2))
rep('손잡이 막대·뿌리',(Y<BY+1)&(Z>808)); rep('막대·뿌리 (손 닿는 끝 2 mm 뺌)',(Y<BY+1)&(Z>808)&(abs(X-45)>2)&(abs(X-125)>2)); rep('접합선 z 787~797',(Z>787)&(Z<797)&(Y>45)); rep('앞 홈 바닥 둘레',(Y<48)&(Z>797)&(Z<802))

if CS=='D':
    i=np.argsort(vm)[-1]; print('최대 자리',P[i].round(1)); k=used&(Y<60); W=6.9*9.81*.272; print('모멘트 N·m',round(W,1)); print('8 N·m 로 줄이면 99.9% / 최대',round(np.percentile(vm[k],99.9)*8/W,1),round(vm.max()*8/W,1),'손잡이 밖(y>40) 최대',round(vm[used&(Y>40)].max()*8/W,1))
