"""모세관 덮개를 바닥 가까이 (z37) 내려 낮은 모자 꼴 받침에 둔 때 고유 진동 (ccx, C3D10). 인자: 이름 기둥두께 메시 나사수"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys
name,tc,ms,ns=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cap=cq.importers.importStep('/root/mfg/check/drum/capillary_cap_placed.step').val()
DZ=-220.   # 덮개를 통째로 내림: 밑 z37
cap=cap.translate(V(0,0,DZ)); top=256.4+DZ
foot=bx(455.5,545,258,342,21.2,23.2)
hat=bx(490,540,300,340,23.1,top).cut(bx(490+tc,540-tc,299,341,23.1,top-tc)).fuse(bx(480,491,300,340,23.1,23.2+tc)).fuse(bx(539,545,300,340,23.1,23.2+tc))
steel=foot.fuse(hat);PAD=float(sys.argv[5])
pad=cq.Solid.makeCylinder(PAD/2,.7,V(515,320,top-.05),V(0,0,1))
t=steel.fuse(pad).fuse(cap);print('덩이',len(t.Solids()),'강판 g',round(steel.Volume()*7.85e-3),'모자만 g',round(hat.Volume()*7.85e-3))
cq.exporters.export(cq.Workplane(t),name+'.step');cq.exporters.export(cq.Workplane(steel),name+'_col.step')
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);o=gmsh.model.occ;o.importShapes(name+'.step');o.synchronize()
for k,v in(("Mesh.MeshSizeMax",ms),("Mesh.ElementOrder",2),("Mesh.Algorithm3D",1)): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(a):i+1 for i,a in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();C=np.array([[ix[int(n)] for n in e] for e in en]);use=np.unique(C)
P=X[C[:,:4]-1];cen=P.mean(1);vol=np.abs(np.linalg.det(P[:,1:]-P[:,:1]))/6
st=cen[:,2]<top;r=np.hypot(cen[:,0]-515,cen[:,1]-320);post=(~st)&(r>14)&(r<22)&(cen[:,2]>263+DZ);EC,RC=(float(sys.argv[6]),float(sys.argv[7])) if len(sys.argv)>7 else (1200.,1.05e-9);r2=RC+22e-6/vol[post].sum()
with open(name+'.inp','w') as g:
    W=g.write;W('*NODE\n');[W('%d,%.5f,%.5f,%.5f\n'%(i,*X[i-1])) for i in use];C2=C[:,[0,1,2,3,4,5,6,7,9,8]]
    for lab,m,E,q,nu in(('S',st,206000,7.85e-9,.3),('P',~st&~post,EC,RC,.38),('Q',post,EC,r2,.38)):
        W(f'*ELEMENT,TYPE=C3D10,ELSET={lab}\n');[W('%d,%s\n'%(k+1,','.join(map(str,C2[k])))) for k in np.where(m)[0]];W(f'*MATERIAL,NAME=M{lab}\n*ELASTIC\n{E},{nu}\n*DENSITY\n{q:.6g}\n*SOLID SECTION,ELSET={lab},MATERIAL=M{lab}\n')
    U=X[use-1];f=U[:,2]>1e9
    SC=((476,278),(540,278),(476,336))[:ns]
    for x,y in SC: f|=(np.hypot(U[:,0]-x,U[:,1]-y)<5)&(U[:,2]<21.3)
    PT=[int(use[np.argmin(((U-np.array(p))**2).sum(1))]) for p in((515,320,top),(545,342,22),(515,292,304+DZ),(515,348,304+DZ))];W('*NSET,NSET=TOP\n');[W(f'{n},\n') for n in PT]
    W('*BOUNDARY\n');[W(f'{n},1,3\n') for n in use[f]];W('*STEP\n*FREQUENCY\n3\n*NODE PRINT,NSET=TOP\nU\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
print(name,sys.argv[2:],'요소',len(en),'고정',int(f.sum()),'Hz',[round(float(l.split()[3]),1) for l in open(name+'.dat') if len(l.split())==5 and l.split()[0].isdigit()][:4],flush=True)

import re
for b in open(name+'.dat').read().split('displacements')[1:3]:
    for l in b.split('\n')[1:9]:
        c=l.split()
        if len(c)==4 and c[0].isdigit(): print('   ',np.round(X[int(c[0])-1]),[round(float(v),1) for v in c[1:]])
    print('   --')
