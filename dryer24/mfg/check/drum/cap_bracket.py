"""모세관 덮개를 아랫하우징 오른 옆벽의 까치발에 세운 때 고유 진동. 벽은 3.0 평판 (보수적).
   인자: 이름 E 메시 아래끝z 살두께 접촉지름"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys
name,E,ms,zl,tw,dc=sys.argv[1],*map(float,sys.argv[2:7]);V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
D='/mnt/project-files/dryer24/hp10/out/parts/'
import os
w=bx(452,455,284,420,70,247)   # 옆벽 살 3.0 평판으로 (안쪽 칸막이·가스켓 도움은 안 셈): 앞 (y284) 과 위는 자유, 아래와 뒤는 고정
cap=cq.importers.importStep('capillary_cap_placed.step').val()
def web(y): return cq.Workplane('XZ',origin=(0,y,0)).polyline([(454.5,245),(456.5,245),(456.5,254),(534,254),(534,246),(454.5,zl)]).close().extrude(-tw).val()
br=bx(456.5,535,302,340,253.5,256.5)
for y in(302,321-tw/2,340-tw): br=br.fuse(web(y))
br=br.fuse(cq.Solid.makeCylinder(4.5,12,V(515,320,245),V(0,0,1)))
if name.startswith('b'): br=br.fuse(cq.Solid.makeCylinder(dc/2,.6,V(515,320,256.45),V(0,0,1)))
cq.exporters.export(cq.Workplane(br),'cap_bracket.step') if os.path.basename(os.getcwd())=='v7' else None
t=w.fuse(br).fuse(cap);print('덩이',len(t.Solids()),'까치발 cm3',round(br.Volume()/1000,1));cq.exporters.export(cq.Workplane(t),name+'.step')
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);o=gmsh.model.occ;o.importShapes(name+'.step');o.synchronize()
for k,v in(("Mesh.MeshSizeMax",ms),("Mesh.ElementOrder",2),("Mesh.Algorithm3D",1)): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(a):i+1 for i,a in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();C=np.array([[ix[int(n)] for n in e] for e in en]);use=np.unique(C)
P=X[C[:,:4]-1];cen=P.mean(1);vol=np.abs(np.linalg.det(P[:,1:]-P[:,:1]))/6
r=np.hypot(cen[:,0]-515,cen[:,1]-320);post=(r>14)&(r<22)&(cen[:,2]>263);rho=1.05e-9;r2=rho+22e-6/vol[post].sum()
with open(name+'.inp','w') as g:
    W=g.write;W('*NODE\n');[W('%d,%.5f,%.5f,%.5f\n'%(i,*X[i-1])) for i in use];C2=C[:,[0,1,2,3,4,5,6,7,9,8]]
    for lab,m in(('P',~post),('Q',post)): W(f'*ELEMENT,TYPE=C3D10,ELSET={lab}\n');[W('%d,%s\n'%(k+1,','.join(map(str,C2[k])))) for k in np.where(m)[0]]
    for lab,q in(('P',rho),('Q',r2)): W(f'*MATERIAL,NAME=M{lab}\n*ELASTIC\n{E},0.4\n*DENSITY\n{q:.6g}\n*SOLID SECTION,ELSET={lab},MATERIAL=M{lab}\n')
    U=X[use-1];fx=use[(U[:,2]<70.1)|(U[:,0]<395.1)|(U[:,1]>419.9)];W('*BOUNDARY\n');[W(f'{n},1,3\n') for n in fx];W('*STEP\n*FREQUENCY\n4\n*NODE FILE\nU\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
print(name,sys.argv[2:],'요소',len(en),'고정',len(fx),'Hz',[round(float(l.split()[3]),1) for l in open(name+'.dat') if len(l.split())==5 and l.split()[0].isdigit()][:4],flush=True)
