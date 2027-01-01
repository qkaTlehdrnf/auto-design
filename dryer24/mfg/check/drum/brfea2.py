# 롤러 받침 2.0 (고체 C3D10): m=0 나사 6개만 고정, m=1 앞 칸막이에 붙임(칸막이 둘레 고정). 축 구멍 두 곳에 롤러 힘
import gmsh,numpy as np,sys,subprocess,math
name,m,F=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);D='/mnt/project-files/dryer24/hp10/out/parts/'
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);o=gmsh.model.occ
v=o.importShapes('g%d.step'%min(m,2));o.synchronize();print([ [round(x,1) for x in gmsh.model.getBoundingBox(*e)] for e in gmsh.model.getEntities(3)])
gmsh.option.setNumber("Mesh.MeshSizeMax",float(sys.argv[4]));gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",8);gmsh.option.setNumber("Mesh.ElementOrder",2);gmsh.option.setNumber("Mesh.Algorithm3D",1);gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(t):i+1 for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();use=sorted({ix[int(n)] for e in en for n in e})
S=lambda f:[i for i in use if f(*X[i-1])]
scr=[(470.4,278.9),(495.2,278.9),(548,289.2),(521.3,300.7)]
side=S(lambda x,y,z:x>594 and any((y-80)**2+(z-c)**2<16 for c in(285,318)))
if m==2: fix=S(lambda x,y,z:x<4.6 and y>40)
elif m==3: fix=S(lambda x,y,z:(x<4.6 or x>595.4) and y>40)
elif m: fix=(side if len(sys.argv)<6 else [])+S(lambda x,y,z:x<300.1 or z>579.9 or (x>595.5 and y<61.1))
else: fix=(side if len(sys.argv)<6 else [])+S(lambda x,y,z:61<=y<63.1 and any((x-a)**2+(z-c)**2<16 for a,c in scr))
h=[S(lambda x,y,z:98<=y<=108 and abs(math.hypot(x-491.6,z-309.7)-7)<.05)]
hx=[S(lambda x,y,z:a<=y<=b and abs(math.hypot(x-491.6,z-309.7)-4.5)<.05) for a,b in((60.9,63.1),(111.9,114.1))]
u=np.array([191.6,0,-228.3]);u/=np.linalg.norm(u)
with open(name+'.inp','w') as g:
    w=g.write;w('*NODE\n');[w('%d,%.5f,%.5f,%.5f\n'%(i,*X[i-1])) for i in use]
    w('*ELEMENT,TYPE=C3D10,ELSET=E\n');[w('%d,%s\n'%(k+1,','.join(str(ix[int(n)]) for n in np.r_[e[:8],e[9],e[8]]))) for k,e in enumerate(en)]
    w('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*SOLID SECTION,ELSET=E,MATERIAL=S\n*BOUNDARY\n');[w(f'{n},1,3\n') for n in fix]
    w('*NSET,NSET=H\n');[w(f'{n}\n') for q in h for n in q]
    w('*STEP\n*STATIC\n*CLOAD\n')
    for q,s in zip(h,(1.,)):    # 롤러 가운데 y103: 앞벽 62, 뒷벽 113
        for n in q: w(f'{n},1,{F*s*u[0]/len(q):.6g}\n{n},3,{F*s*u[2]/len(q):.6g}\n')
    w('*NODE PRINT,NSET=H\nU\n*NODE FILE\nU\n*EL FILE\nS\n*EL PRINT,ELSET=E\nS\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
t=open(name+'.dat').read();U={}
for l in t.split('stresses')[0].split('\n'):
    c=l.split()
    if len(c)==4 and c[0].isdigit():U[int(c[0])]=np.array(list(map(float,c[1:])))
d=[np.mean([U[n] for n in q],0) for q in h];r=d[0]
vm=[]
for l in t.split('stresses')[1].split('\n')[1:]:
    c=l.split()
    if len(c)>=8:
        s=list(map(float,c[2:8]));vm.append(math.sqrt(.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*(s[3]**2+s[4]**2+s[5]**2)))
print(name,'절점',len(use),'고정',len(fix),'축 이동',[np.round(x,3).tolist() for x in d],'롤러 자리 힘 방향',round(float(r@u),3),'99.9% 응력',round(np.percentile(vm,99.9)),flush=True)
