"""모세관 덮개 + 팔 + 모듈 윗판 조각의 고유 진동 (고체 C3D10, ccx). 코일 구리 무게는 기둥·갓 밀도에 더함.
   인자: 이름 dx dz E(MPa) 메시 꼴"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys,math
name,dx,dz,E,ms,form=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cap=cq.importers.importStep('capillary_cap_placed.step').val().translate(cq.Vector(dx,0,dz));cx=515+dx;zb=257+dz
zp=256.
if form=='A':   # 처음 안: 좁은 팔 하나, 나사 하나
    arm=bx(436,cx-16,313,329,257,259.5)
    for y in(313,327.2): arm=arm.fuse(bx(436,cx-16,y,y+1.8,250.5,257)).fuse(bx(458,cx-16,y,y+1.8,246,257))
    boss=[(444,321)];zp=257.
else:
    y0,y1=312,349;arm=bx(434,cx-17,y0,y1,zp,zp+2.5)
    for y in(312,329.5,347): arm=arm.fuse(bx(434,cx-17,y,y+2,250.5,zp)).fuse(bx(457,cx+12 if y!=347 else cx,y,y+2,246,max(zb+1,zp)))
    boss=[(444,319),(444,342)]
plate=bx(405,455,270,375,246.5,249.5);t=cap.fuse(arm)
for x,y in boss: t=t.fuse(cq.Solid.makeCylinder(4,zp-249.5,cq.Vector(x,y,249.5),cq.Vector(0,0,1)))
t=t.fuse(plate)
print('덩이',len(t.Solids()),'팔 부피 cm3',round(arm.Volume()/1000,2));cq.exporters.export(cq.Workplane(t),name+'.step')
if form=='B': cq.exporters.export(cq.Workplane(cap.fuse(arm)),'cap_arm_B.step')
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);o=gmsh.model.occ;o.importShapes(name+'.step');o.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax",ms);gmsh.option.setNumber("Mesh.ElementOrder",2);gmsh.option.setNumber("Mesh.Algorithm3D",1);gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(a):i+1 for i,a in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();use=sorted({ix[int(n)] for e in en for n in e})
cen=np.array([X[[ix[int(n)]-1 for n in e[:4]]].mean(0) for e in en])
vol=np.array([abs(np.linalg.det(X[[ix[int(n)]-1 for n in e[1:4]]]-X[ix[int(e[0])]-1]))/6 for e in en])
post=(np.hypot(cen[:,0]-cx,cen[:,1]-320)>14)&(cen[:,2]>zb+6)&(np.hypot(cen[:,0]-cx,cen[:,1]-320)<22)
rho=1.05e-9;mc=22e-6;r2=rho+mc/vol[post].sum();print('요소',len(en),'움직이는 무게 g',round((vol[cen[:,2]>249.6].sum()*rho+mc)*1e6,1))
with open(name+'.inp','w') as g:
    w=g.write;w('*NODE\n');[w('%d,%.5f,%.5f,%.5f\n'%(i,*X[i-1])) for i in use]
    for lab,m in(('P',~post),('Q',post)): w(f'*ELEMENT,TYPE=C3D10,ELSET={lab}\n');[w('%d,%s\n'%(k+1,','.join(str(ix[int(n)]) for n in np.r_[en[k][:8],en[k][9],en[k][8]]))) for k in np.where(m)[0]]
    for lab,r in(('P',rho),('Q',r2)): w(f'*MATERIAL,NAME=M{lab}\n*ELASTIC\n{E},0.4\n*DENSITY\n{r:.6g}\n*SOLID SECTION,ELSET={lab},MATERIAL=M{lab}\n')
    fix=[i for i in use if X[i-1][2]<249.6 and(X[i-1][0]<405.1 or X[i-1][1]<270.1 or X[i-1][1]>374.9)]
    if 'W' in form or len(sys.argv)>7: fix+=[i for i in use if X[i-1][2]<246.6 and X[i-1][0]>449.9 and X[i-1][0]<455.1 and X[i-1][2]>246.4]
    w('*BOUNDARY\n');[w(f'{n},1,3\n') for n in sorted(set(fix))];w('*STEP\n*FREQUENCY\n4\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
L=open(name+'.dat').read().split('\n');print(name,'Hz',[l.split()[3] for l in L if len(l.split())==5 and l.split()[0].isdigit()][:4],flush=True)
