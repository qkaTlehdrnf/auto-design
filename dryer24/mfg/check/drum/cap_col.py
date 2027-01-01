"""모세관 덮개를 받침판에서 올라온 강판 기둥에 세운 때 고유 진동 (ccx, C3D10). 인자: 이름 기둥두께 메시 나사수"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys
name,tc,ms,ns=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cap=cq.importers.importStep('/root/mfg/check/drum/capillary_cap_placed.step').val()
FX=562 if name[0] in 'jk' else 535
foot=bx(455.5,FX,240,340,21.2,23.2).cut(bx(472,536,239,262,20,24))
x0,x1,y0,y1=497,533,304,330
col=bx(x0,x1,y0,y0+tc,23.2,256.4).fuse(bx(x0,x0+tc,y0,y1,23.2,256.4)).fuse(bx(x1-tc,x1,y0,y1,23.2,256.4)).fuse(bx(x0,x1,y0,y1,256.4-tc-.5,256.4))
col=col.fuse(bx(x0,x1,278,y0+.1,23.2,23.2+tc)).fuse(bx(x0-9,x0+.1,y0,y1,23.2,23.2+tc))   # 꺾은 발 둘 (점용접)
CL=name[0] in 'ghjk'
if CL: col=col.fuse(bx(x0,x1,y1-tc,y1,23.2,256.4))   # 닫힌 상자
steel=foot.fuse(col)
WIDE=len(sys.argv)>5; PAD=float(sys.argv[5]) if WIDE else 12.
if WIDE:   # 앞 판을 아래에서 넓혀 등뼈 (x586) 까지: 세 점 받침
    steel=steel.fuse(bx(460,586,y0,y0+tc,23.1,75)).fuse(bx(460,586,y0-12,y0+.1,23.2,23.2+tc)).fuse(bx(586,587.5,285,330,24.4,75))
if name[0]=='k':   # 실제 등뼈 전체 (양 끝 고정) + 뒤 날개판
    steel=steel.fuse(bx(586,587.5,194,593,24.4,75)).fuse(bx(x1-.1,586,y1-tc,y1,23.1,60)).fuse(bx(x0-20,x0+.1,y1-tc,y1,23.1,60))
pad=cq.Solid.makeCylinder(PAD/2,.7,V(515,320,256.35),V(0,0,1))
t=steel.fuse(pad).fuse(cap);print('덩이',len(t.Solids()),'강판 g',round(steel.Volume()*7.85e-3),'기둥만 g',round(col.Volume()*7.85e-3))
cq.exporters.export(cq.Workplane(t),name+'.step');cq.exporters.export(cq.Workplane(steel),name+'_col.step')
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);o=gmsh.model.occ;o.importShapes(name+'.step');o.synchronize()
for k,v in(("Mesh.MeshSizeMax",ms),("Mesh.ElementOrder",2),("Mesh.Algorithm3D",1)): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(a):i+1 for i,a in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();C=np.array([[ix[int(n)] for n in e] for e in en]);use=np.unique(C)
P=X[C[:,:4]-1];cen=P.mean(1);vol=np.abs(np.linalg.det(P[:,1:]-P[:,:1]))/6
st=cen[:,2]<256.4;r=np.hypot(cen[:,0]-515,cen[:,1]-320);post=(~st)&(r>14)&(r<22)&(cen[:,2]>263);EC,RC=(float(sys.argv[6]),float(sys.argv[7])) if len(sys.argv)>7 else (1200.,1.05e-9);r2=RC+22e-6/vol[post].sum()
with open(name+'.inp','w') as g:
    W=g.write;W('*NODE\n');[W('%d,%.5f,%.5f,%.5f\n'%(i,*X[i-1])) for i in use];C2=C[:,[0,1,2,3,4,5,6,7,9,8]]
    for lab,m,E,q,nu in(('S',st,206000,7.85e-9,.3),('P',~st&~post,EC,RC,.38),('Q',post,EC,r2,.38)):
        W(f'*ELEMENT,TYPE=C3D10,ELSET={lab}\n');[W('%d,%s\n'%(k+1,','.join(map(str,C2[k])))) for k in np.where(m)[0]];W(f'*MATERIAL,NAME=M{lab}\n*ELASTIC\n{E},{nu}\n*DENSITY\n{q:.6g}\n*SOLID SECTION,ELSET={lab},MATERIAL=M{lab}\n')
    U=X[use-1];f=U[:,2]>1e9
    for x,y in(((476,278),(540,278),(476,336)) if name[0]=='k' else ((464,250),(525,285),(505,285))[:ns]): f|=(np.hypot(U[:,0]-x,U[:,1]-y)<5)&(U[:,2]<21.3)
    if name[0]=='k': f|=(U[:,0]>585.9)&((U[:,1]<194.1)|(U[:,1]>592.9))
    elif WIDE: f|=(U[:,0]>585.9)&((U[:,1]<285.1)|(U[:,1]>329.9))
    if name[0]=='h': f|=(np.hypot(U[:,0]-476,U[:,1]-334)<5)&(U[:,2]<21.3)   # 뒤 나사 M4 (476,334)
    if name[0]=='j': f|=((np.hypot(U[:,0]-476,U[:,1]-334)<5)|(np.hypot(U[:,0]-548,U[:,1]-330)<5))&(U[:,2]<21.3)   # 뒤 나사 둘
    PT=[int(use[np.argmin(((U-np.array(p))**2).sum(1))]) for p in((515,304,256),(515,304,140),(515,304,24),(497,330,24),(533,330,24),(515,292,304))];W('*NSET,NSET=TOP\n');[W(f'{n},\n') for n in PT]
    W('*BOUNDARY\n');[W(f'{n},1,3\n') for n in use[f]];W('*STEP\n*FREQUENCY\n3\n*NODE PRINT,NSET=TOP\nU\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
print(name,sys.argv[2:],'요소',len(en),'고정',int(f.sum()),'Hz',[round(float(l.split()[3]),1) for l in open(name+'.dat') if len(l.split())==5 and l.split()[0].isdigit()][:4],flush=True)

import re
for b in open(name+'.dat').read().split('displacements')[1:3]:
    for l in b.split('\n')[1:9]:
        c=l.split()
        if len(c)==4 and c[0].isdigit(): print('   ',np.round(X[int(c[0])-1]),[round(float(v),1) for v in c[1:]])
    print('   --')
