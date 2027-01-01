# 윗판 0.8 셸, 옆판 턱에는 누를 때만 닿음, 뒤 걸이 둘은 들림만 막음, 앞 왼쪽 나사. 오른쪽 앞 모서리를 F 로 듦
import gmsh,numpy as np,sys
name,F=sys.argv[1],float(sys.argv[2]); HK=[tuple(map(float,h.split(','))) for h in sys.argv[3:]]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); o=gmsh.model.occ
o.addRectangle(0,0,0,600,647); o.synchronize()
for d,c in gmsh.model.getBoundary([(2,1)],oriented=False):
    a=gmsh.model.getBoundingBox(1,c)
    if a[4]<1: o.extrude([(1,c)],0,0,-7)
    elif a[1]>646: o.extrude([(1,c)],0,0,-19)
o.synchronize(); o.fragment(gmsh.model.getEntities(2),[]); o.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax",14); gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); idx={int(t):i+1 for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(2); en=en[list(et).index(9)].reshape(-1,6); en=[[idx[int(n)] for n in e] for e in en]; gmsh.finalize()
P=lambda f:[i+1 for i,p in enumerate(X) if f(*p)]
side=P(lambda x,y,z:abs(z)<1e-6 and (x<.1 or x>599.9 or abs(y)<.1)); lock=P(lambda x,y,z:abs(z)<1e-6 and (x-17)**2+(y-30)**2<100)
hk=[P(lambda x,y,z:abs(z)<1e-6 and (x-a)**2+(y-b)**2<=12**2) for a,b in [(247,640),(353,640)]+HK]; cor=P(lambda x,y,z:abs(z)<1e-6 and (x-590)**2+(y-6)**2<=144)
fr=lambda a:min(P(lambda x,y,z:abs(z)<1e-6 and abs(y)<.1),key=lambda n:abs(X[n-1][0]-a))
with open(name+'.inp','w') as g:
    w=g.write; w('*NODE\n'); [w(f'{i+1},{p[0]:.5f},{p[1]:.5f},{p[2]:.5f}\n') for i,p in enumerate(X)]; GN=side+[n for h in hk for n in h]; NN=len(X); [w(f'{NN+j+1},{X[n-1][0]:.5f},{X[n-1][1]:.5f},-300.\n') for j,n in enumerate(GN)]; J=0
    w('*ELEMENT,TYPE=S6,ELSET=E\n'); [w(f'{j+1},'+','.join(map(str,e))+'\n') for j,e in enumerate(en)]
    k=len(en); w('*ELEMENT,TYPE=SPRINGA,ELSET=C\n')
    for n in side: k+=1; J+=1; w(f'{k},{NN+J},{n}\n')
    w('*ELEMENT,TYPE=SPRINGA,ELSET=U\n')
    for h in hk:
        for n in h: k+=1; J+=1; w(f'{k},{NN+J},{n}\n')
    w('*SPRING,ELSET=C,NONLINEAR\n\n-100.,-2.\n0.,0.\n0.4,200.\n*SPRING,ELSET=U,NONLINEAR\n\n-0.4,-200.\n0.,0.\n300.,3.\n')
    w('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*PLASTIC\n200,0\n300,0.15\n*DENSITY\n7.85e-9\n*SHELL SECTION,ELSET=E,MATERIAL=S\n0.8\n*BOUNDARY\n'); w(f'{NN+1},1,3\n' if 0 else f'{NN+1},{NN+len(GN)},1\n'.replace(',1\n',',1,3\n') if 0 else ''.join(f'{NN+j+1},1,3\n' for j in range(len(GN)))); [w(f'{n},1,3\n') for n in lock]; w(f'{hk[0][0]},1,2\n')
    w('*NSET,NSET=ND\n%d\n%d\n*NSET,NSET=NU\n'%(fr(20),fr(590))); [w(f'{n}\n') for n in cor]
    for s in(F*.2,F,0.):
        w('*STEP,NLGEOM,INC=200\n*STATIC\n0.05,1.,1e-7,0.25\n*DLOAD,OP=NEW\nE,GRAV,9810,0,0,-1\n*CLOAD,OP=NEW\n'); [w(f'{n},3,{s/len(cor):.6g}\n') for n in cor]
        w('*NODE PRINT,NSET=NU,FREQUENCY=300\nU\n*EL PRINT,ELSET=E,FREQUENCY=300\nPEEQ\n*END STEP\n')
print(name,len(X))
