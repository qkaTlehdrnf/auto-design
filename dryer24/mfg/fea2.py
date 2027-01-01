# 앞판 + 경첩판 네 조각 (따로 놓인 두께 T, 나사 자리에서만 이음) + 오른 옆판 앞 턱 (휘는 0.8). 큰 변형 + 항복.
# 인자: 모멘트 N·m, 이름, 혀 높이, 혀 두께, 턱 덧판 두께 (0 = 없음), 혀 가운데 z 위/아래
import gmsh,numpy as np,sys
M,name=float(sys.argv[1])*1000,sys.argv[2]; TH,TT,DB=map(float,sys.argv[3:6]); ZU,ZL=(float(v) for v in sys.argv[6:8]) if len(sys.argv)>7 else (604,456)
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); o=gmsh.model.occ
r=o.addRectangle(0,20,0,600,822); hs=[(2,o.addDisk(300,530,0,190,190)),(2,o.addRectangle(159,43,0,282,201)),(2,o.addRectangle(18,693.5,0,129.5,160)),(2,o.addRectangle(226,772,0,357,60))]
out,_=o.cut([(2,r)],hs); o.synchronize()
for d,c in gmsh.model.getBoundary(out,oriented=False):
    a=gmsh.model.getBoundingBox(1,c); e=lambda i,v:abs(a[i]-v)<.5 and abs(a[i+3]-v)<.5
    if e(0,0) or e(0,600): o.extrude([(1,c)],0,0,13)
    elif e(1,842) and a[0]>140: o.extrude([(1,c)],0,0,10)
    elif a[0]>158 and a[3]<442 and a[1]>42 and a[4]<245: o.extrude([(1,c)],0,0,10)
    elif abs(a[3]-a[0]-380)<2: o.extrude([(1,c)],0,0,4)
o.addRectangle(512.5,444,0,29,172)
o.synchronize(); o.fragment(gmsh.model.getEntities(2),[])
SPl=2.5; TP=5.2
for z0,z1,zc in((432,498,ZL),(562,628,ZU)):
    o.fuse([(2,o.addRectangle(506,z0,TP,35,z1-z0))],[(2,o.addRectangle(530,zc-TH/2,TP,62,TH))])
fl=o.addRectangle(584.2,300,SPl,13.8,460); o.addRectangle(584.2,ZL-35,SPl,13.8,70); o.addRectangle(584.2,ZU-35,SPl,13.8,70); o.synchronize()
S=[e for e in gmsh.model.getEntities(2) if abs(gmsh.model.occ.getCenterOfMass(2,e[1])[2]-SPl)<1e-3 and gmsh.model.occ.getCenterOfMass(2,e[1])[0]>584]
o.fragment(S,[]); o.synchronize()
for d,c in gmsh.model.getEntities(1):
    a=gmsh.model.getBoundingBox(1,c)
    if abs(a[0]-598)<.01 and abs(a[3]-598)<.01 and abs(a[2]-SPl)<.01 and abs(a[5]-SPl)<.01: o.extrude([(1,c)],0,0,120)
o.synchronize(); 
f=gmsh.model.mesh.field; b=f.add("Box"); [f.setNumber(b,k,v) for k,v in dict(VIn=5,VOut=20,XMin=500,XMax=601,YMin=420,YMax=640,ZMin=-1,ZMax=20,Thickness=60).items()]; f.setAsBackgroundMesh(b)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary",0); gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); idx={int(t):i for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(2); en=en[list(et).index(9)].reshape(-1,6); en=np.array([[idx[int(n)] for n in e] for e in en]); gmsh.finalize()
used=np.unique(en); re=-np.ones(len(X),int); re[used]=range(len(used)); X=X[used]; en=re[en]
c=X[en[:,:3]].mean(1); zp=lambda v:abs(c[:,2]-v)<1e-3
bar=zp(0)&(c[:,0]>512.5)&(c[:,0]<541.5)&(c[:,1]>444)&(c[:,1]<616); ton=zp(TP)&(c[:,0]<595)&(c[:,0]>505)
side=((c[:,0]>584)&zp(SPl)); wall=(abs(c[:,0]-598)<1e-3)&(c[:,2]>SPl+.01); dbl=side&((abs(c[:,1]-ZL)<35)|(abs(c[:,1]-ZU)<35)) if DB else side&False
pan=~(bar|ton|side|wall)
npan=set(np.unique(en[pan|bar])); nton=set(np.unique(en[ton])); nsd=set(np.unique(en[side]))
def shp(tri,p):
    A=X[tri[:3]][:,:2]; T=np.array([[A[0][0]-A[2][0],A[1][0]-A[2][0]],[A[0][1]-A[2][1],A[1][1]-A[2][1]]]); l=np.linalg.solve(T,p-A[2]); L=np.array([*l,1-l.sum()])
    return L
eq=[]; dep=set()
def tie(src,elset,dofs):
    for n in src:
        for e in np.where(elset)[0]:
            if abs(c[e]-X[n])[:2].max()>16: continue
            L=shp(en[e],X[n][:2])
            if L.min()>-1e-6:
                N=[L[0]*(2*L[0]-1),L[1]*(2*L[1]-1),L[2]*(2*L[2]-1),4*L[0]*L[1],4*L[1]*L[2],4*L[2]*L[0]]
                for d in dofs:
                    if (n,d) in dep: continue
                    dep.add((n,d)); eq.append([(n,d,1.)]+[(en[e][k],d,-v) for k,v in enumerate(N) if abs(v)>1e-9])
                break
        else: raise SystemExit(f'짝 없음 {X[n]}')
for x,z in((523,606),(523,454),(528,575),(528,485)): tie([n for n in nton if (X[n][0]-x)**2+(X[n][1]-z)**2<=4.6**2],pan|bar,(1,2,3))
up=[n for n in nton if 585.5<=X[n][0]<=592 and abs(X[n][1]-ZU)<=TH/2+.01]; tie(up,side,(3,))          # 위 혀가 턱을 앞으로 당김
lo=[n for n in npan if 585.5<=X[n][0]<=596.5 and abs(X[n][1]-ZL)<=TH/2 and abs(X[n][2])<1e-6]; tie(lo,side,(3,))   # 아래는 앞판이 턱을 밈
near=lambda x,z,r,h=0:[i for i,p in enumerate(X) if abs(p[2]-h)<1e-6 and (p[0]-x)**2+(p[1]-z)**2<=r*r]
q=[i for i in npan if abs(X[i][2])<1e-6 and 512.4<=X[i][0]<=541.6 and 443.9<=X[i][1]<=616.1]; a=np.array([X[i][1]-530 for i in q]); a-=a.mean(); k=M/(a*a).sum()
DE=sorted((n for n in q if abs(X[n][0]-512.5)<.1),key=lambda n:X[n][1]); D0,D1=DE[0],DE[-1]
with open(name+'.inp','w') as g:
    w=g.write; w('*NODE\n'); [w(f'{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n') for i,p in enumerate(X)]
    sets=dict(P=pan,B=bar,T=ton,F=side&~dbl,G=dbl,W=wall)
    for s,m in sets.items():
        if m.any(): w(f'*ELEMENT,TYPE=S6,ELSET={s}\n'); [w(f'{j+1},'+','.join(str(v+1) for v in en[j])+'\n') for j in np.where(m)[0]]
    w('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*PLASTIC\n200,0\n300,0.15\n*MATERIAL,NAME=H\n*ELASTIC\n205000,0.3\n*PLASTIC\n355,0\n470,0.12\n*MATERIAL,NAME=E\n*ELASTIC\n205000,0.3\n')
    for s,m,t in(('P','S',.8),('B','E',5),('T','H',TT),('F','S',.8),('G','S',.8+DB),('W','S',.8)):
        if sets[s].any(): w(f'*SHELL SECTION,ELSET={s},MATERIAL={m}\n{t}\n')
    for t in eq:
        w(f'*EQUATION\n{len(t)}\n'); [w(','.join(f'{n+1},{d},{v:.8f}' for n,d,v in t[i:i+4])+'\n') for i in range(0,len(t),4)]
    w('*BOUNDARY\n')
    for i,p in enumerate(X):
        if abs(p[0]-598)<1e-3 and p[2]>SPl+119.9: w(f'{i+1},1,3\n')
        if abs(p[2])<1e-6 and p[1]>841.9 and p[0]>150: w(f'{i+1},3,3\n')
    for z in(456,604): [w(f'{n+1},3,3\n') for n in near(13,z,8)]
    for x,z in((12,100),(588,100),(60,30)): [w(f'{n+1},1,3\n') for n in near(x,z,6)]
    for s,m in(('ND',[D0,D1]),('NU',up),('NL',lo)): w(f'*NSET,NSET={s}\n'); [w(f'{n+1}\n') for n in m]
    for F in(1.,0.):
        w('*STEP,NLGEOM,INC=120\n*STATIC\n0.15,1.,1e-5,0.45\n*CLOAD,OP=NEW\n'); [w(f'{n+1},3,{-F*k*v}\n') for n,v in zip(q,a)]
        w('*NODE PRINT,NSET=ND,FREQUENCY=200\nU\n*NODE PRINT,NSET=NU,FREQUENCY=200\nU\n')
        for s in sets:
            if sets[s].any() and s!='B': w(f'*EL PRINT,ELSET={s},FREQUENCY=200\nS,PEEQ\n')
        w('*END STEP\n')
print(name,'절점',len(X),'짝',len(eq))
