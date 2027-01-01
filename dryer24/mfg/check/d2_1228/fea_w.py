# D2 앞판 셸 (강판 0.8, 옆 되접음 13, 위 10, 필터 구멍 턱 10, 문 구멍 테 4), 점 고정, 큰 변형 + 항복 200 MPa, 하중 넣고 빼기
import gmsh,numpy as np,sys
H,case,name=sys.argv[1:4]; SZ=float(sys.argv[4]) if len(sys.argv)>4 else 12
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); o=gmsh.model.occ
r=o.addRectangle(0,20,0,600,822); hs=[(2,o.addDisk(300,530,0,190,190)),(2,o.addRectangle(159,43,0,282,201)),(2,o.addRectangle(18,693.5,0,129.5,160)),(2,o.addRectangle(226,772,0,357,60))]
if len(sys.argv)>5: hs.append((2,o.addRectangle(*[float(v) for v in sys.argv[5].split(',')][:2],0,*[float(v) for v in sys.argv[5].split(',')][2:])))
out,_=o.cut([(2,r)],hs); o.synchronize()
for d,c in gmsh.model.getBoundary(out,oriented=False):
    a=gmsh.model.getBoundingBox(1,c); e=lambda i,v:abs(a[i]-v)<.5 and abs(a[i+3]-v)<.5
    if e(0,0) or e(0,600): o.extrude([(1,c)],0,0,13)
    elif e(1,842) and a[0]>140: o.extrude([(1,c)],0,0,10)
    elif a[0]>158 and a[3]<442 and a[1]>42 and a[4]<245: o.extrude([(1,c)],0,0,10)
    elif abs(a[3]-a[0]-380)<2: o.extrude([(1,c)],0,0,4)
o.synchronize(); o.fragment(gmsh.model.getEntities(2),[]); o.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax",SZ); gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); idx={int(t):i+1 for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(2); en=en[list(et).index(9)].reshape(-1,6); en=np.array([[idx[int(n)] for n in e] for e in en]); gmsh.finalize()
cen=X[en[:,:3]-1].mean(1); tap=(cen[:,2]<.1)&(cen[:,0]>506)&(cen[:,0]<541)&(cen[:,1]>432)&(cen[:,1]<628)
if H=='four': tap|=(cen[:,2]<.1)&(cen[:,0]>59)&(cen[:,0]<94)&(((cen[:,1]>432)&(cen[:,1]<498))|((cen[:,1]>562)&(cen[:,1]<628)))|((cen[:,2]<.1)&(cen[:,0]>8)&(cen[:,0]<=59)&(((cen[:,1]>442)&(cen[:,1]<470))|((cen[:,1]>590)&(cen[:,1]<618))))
if H in('tong','four'): tap|=(cen[:,2]<.1)&(cen[:,0]>=541)&(cen[:,0]<592)&(((cen[:,1]>442)&(cen[:,1]<470))|((cen[:,1]>590)&(cen[:,1]<618)))
near=lambda x,z,r:[i+1 for i,p in enumerate(X) if abs(p[2])<1e-6 and (p[0]-x)**2+(p[1]-z)**2<=r*r]
HK=dict(d2=[(12,713),(12,770),(588,713),(588,770)],four=[(587,456),(587,604),(13,456),(13,604)],tong=[(12,713),(12,770),(588,713),(588,770),(587,456),(587,604)],mid=[(12,713),(12,770),(588,713),(588,770),(12,300),(588,300),(12,500),(588,500)])[H]
with open(name+'.inp','w') as f:
    w=f.write; w('*NODE\n'); [w(f'{i+1},{p[0]},{p[1]},{p[2]}\n') for i,p in enumerate(X)]
    for s,m in(('P',~tap),('T',tap)): w(f'*ELEMENT,TYPE=S6,ELSET={s}\n'); [w(f'{j+1},'+','.join(map(str,en[j]))+'\n') for j in np.where(m)[0]]
    w('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*PLASTIC\n200,0\n300,0.15\n*MATERIAL,NAME=E\n*ELASTIC\n205000,0.3\n*SHELL SECTION,ELSET=P,MATERIAL=S\n0.8\n*SHELL SECTION,ELSET=T,MATERIAL=E\n3.8\n*BOUNDARY\n')
    for x,z in HK: [w(f'{n},3,3\n') for n in near(x,z,8)]
    for x,z in((12,100),(588,100),(60,30)): [w(f'{n},1,3\n') for n in near(x,z,6)]
    [w(f'{i+1},3,3\n') for i,p in enumerate(X) if abs(p[2]-0)<1e-6 and p[1]>841.9 and p[0]>150]   # 윗판 앞 턱이 위 끝을 눌러 줌
    if case[0]=='p':
        x,z={'pt':(300,292),'pr':(446,140),'pe':(6,400),'pl':(83,686),'pu':(592,740),'ps':(9,836),'pb':(592,280)}[case]; q=near(x,z,10); F0=10. if case=='ps' else 50.; L=[(n,F0/len(q)) for n in q]
    else:
        M=float(case[1:])*1000; q=[i+1 for i,p in enumerate(X) if abs(p[2])<1e-6 and 506<=p[0]<=541 and 432<=p[1]<=628]; a=np.array([X[n-1][1]-530 for n in q]); a=a-a.mean(); k=M/(a*a).sum(); L=[(n,-k*v) for n,v in zip(q,a)]
    if case[0]=='p': L=[(n,-v) for n,v in L]
    WL=[i+1 for i,p in enumerate(X) if abs(p[2])<1e-6 and 38<p[1]<246 and (149.5<p[0]<153.5 or 451.5<p[0]<455.5)]; ED=[i+1 for i,p in enumerate(X) if abs(p[2])<1e-6 and (p[0]<.1 or p[0]>599.9)]
    LD=[n for n,_ in L]; HT=near(523,606,5)+near(523,454,5)
    for s,g in(('W',WL),('D',ED),('L',LD),('J',HT)): w(f'*NSET,NSET={s}\n'); [w(f'{n}\n') for n in g]
    for F in(1.,0.):
        w('*STEP,NLGEOM,INC=80\n*STATIC\n0.2,1.,1e-4,0.34\n*CLOAD,OP=NEW\n'); [w(f'{n},3,{F*v}\n') for n,v in L]
        for s in'WDLJ': w(f'*NODE PRINT,NSET={s},FREQUENCY=100\nU\n')
        w('*EL PRINT,ELSET=P,FREQUENCY=100\nPEEQ\n*END STEP\n')
print(name,len(X))
