import gmsh, numpy as np, sys
FL=float(sys.argv[1]); HZ=[float(q) for q in sys.argv[2].split(',')] if sys.argv[2]!='0' else []; OUT=sys.argv[3]   # 필터 구멍 둘레 되접은 턱 (mm), 0 이면 없음
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0)
o=gmsh.model.occ
r=o.addRectangle(0,20,0,600,809)
h1=o.addDisk(300,530,0,190,190); h2=o.addRectangle(159,43,0,282,201); h3=o.addRectangle(230,772,0,350,50)
out,_=o.cut([(2,r)],[(2,h1),(2,h2),(2,h3)]); o.synchronize()
ext=[]
# 필터 구멍 네 변 / 문 구멍 테 (4 mm, 지금 CAD 의 ytube)
for (d,c) in gmsh.model.getBoundary(out,oriented=False):
    xmin,ymin,zmin,xmax,ymax,zmax=gmsh.model.getBoundingBox(1,c)
    if 158<xmin<442 and 42<ymin and ymax<245 and FL>0 and xmax-xmin<1: ext+=o.extrude([(1,c)],0,0,FL)
    elif abs((xmax-xmin)-380)<2: ext+=o.extrude([(1,c)],0,0,4)
o.synchronize()
surf=[s for s in gmsh.model.getEntities(2)]
o.fragment(surf,[]); o.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax",5)
gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); o.removeAllDuplicates(); o.synchronize(); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
nt,xyz,_=gmsh.model.mesh.getNodes(); xyz=xyz.reshape(-1,3); idx={int(t):i+1 for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(2); k=list(et).index(9); en=en[k].reshape(-1,6)
pts=[(156,140),(446,140),(300,292)]
with open(OUT+'.inp','w') as f:
    f.write('*NODE\n'); [f.write(f'{i+1},{p[0]},{p[1]},{p[2]}\n') for i,p in enumerate(xyz)]
    f.write('*ELEMENT,TYPE=S6,ELSET=P\n'); [f.write(f'{j+1},'+','.join(str(idx[int(n)]) for n in e)+'\n') for j,e in enumerate(en)]
    edge=[i+1 for i,p in enumerate(xyz) if abs(p[2])<1e-6 and (p[0]<1e-6 or p[0]>600-1e-6 or p[1]<20+1e-6 or p[1]>829-1e-6)]
    f.write('*NSET,NSET=E\n'); [f.write(f'{n}\n') for n in edge]
    hk=[i+1 for i,p in enumerate(xyz) if abs(p[2]-FL)<0.3 and (abs(p[0]-159)<0.3 or abs(p[0]-441)<0.3) and any(abs(p[1]-z)<4 for z in HZ)]
    f.write('*NSET,NSET=HK\n'); [f.write(f'{n}\n') for n in hk]
    f.write('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*SHELL SECTION,ELSET=P,MATERIAL=S\n0.8\n*BOUNDARY\nE,1,3\n'+('HK,3,3\n' if HZ else ''))
    w=[i+1 for i,p in enumerate(xyz) if abs(p[2])<1e-6 and 38<p[1]<246 and (149.5<p[0]<153.5 or 451.5<p[0]<455.5)]
    f.write('*NSET,NSET=W\n'); [f.write(f'{n}\n') for n in w]
    for j,(x,z) in enumerate(pts):
        near=[i+1 for i,p in enumerate(xyz) if abs(p[2])<1e-6 and (p[0]-x)**2+(p[1]-z)**2<=25]
        f.write(f'*NSET,NSET=L{j}\n'); [f.write(f'{n}\n') for n in near]
        f.write('*STEP\n*STATIC\n*CLOAD\n'); [f.write(f'{n},3,{50/len(near)}\n') for n in near]
        f.write('*NODE PRINT,NSET=L%d\nU\n*NODE PRINT,NSET=W\nU\n*END STEP\n'%j)
gmsh.finalize(); print(len(xyz))
