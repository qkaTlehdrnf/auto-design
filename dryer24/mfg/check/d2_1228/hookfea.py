# 윗판 0.8 + 앞 턱 + 걸이 1.2 (턱 안쪽 x WL~583 용접) + 옆판 위 턱 0.8 + 옆판 벽 60. 걸이와 턱은 누를 때만 닿음
import gmsh,numpy as np,sys
name=sys.argv[1]; Y0,Y1,WL,FF=map(float,sys.argv[2:6]); ANG=float(sys.argv[6]) if len(sys.argv)>6 else 0
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); o=gmsh.model.occ; R=o.addRectangle
o.addRectangle(0,.4,0,600,646.6); o.synchronize()
for d,c in gmsh.model.getBoundary([(2,1)],oriented=False):
    a=gmsh.model.getBoundingBox(1,c)
    if a[4]<1: o.extrude([(1,c)],0,0,-7)
    elif a[1]>646: o.extrude([(1,c)],0,0,-19)
ZA=-2.2; ZF=-.8
w=o.addPolygon if 0 else None
def quad(p):
    q=[o.addPoint(*a) for a in p]; l=[o.addLine(q[i],q[(i+1)%4]) for i in range(4)]; return o.addPlaneSurface([o.addCurveLoop(l)])
quad([(WL,.4,ZA),(583,.4,ZA),(583,.4,-6),(WL,.4,-6)])
AX=max(WL,553.)
a1=R(AX,.4,ZA,583-AX,Y1-.4); a2=R(583,Y0,ZA,5.2,Y1-Y0)
f=R(584.2,13.3,ZF,15.4,247); o.synchronize()
for d,c in gmsh.model.getBoundary([(2,f)],oriented=False):
    a=gmsh.model.getBoundingBox(1,c)
    if a[0]>599.5: o.extrude([(1,c)],0,0,-60)
pads=[R(584.2,Y0,ZF,4.0,Y1-Y0),R(584.2,Y0,ZA,4.0,Y1-Y0)]
if ANG: pads.append(R(584.2,13.3,ZF,15.4,ANG-13.3))
o.synchronize(); o.fragment(gmsh.model.getEntities(2),[]); o.synchronize()
fd=gmsh.model.mesh.field; b=fd.add("Box"); [fd.setNumber(b,k,v) for k,v in dict(VIn=1.8,VOut=16,XMin=WL-5,XMax=601,YMin=-1,YMax=Y1+25,ZMin=-25,ZMax=1,Thickness=90).items()]; fd.setAsBackgroundMesh(b)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary",0); gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); idx={int(t):i for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(2); en=en[list(et).index(9)].reshape(-1,6); en=np.array([[idx[int(n)] for n in e] for e in en]); gmsh.finalize()
used=np.unique(en); re=-np.ones(len(X),int); re[used]=range(len(used)); X=X[used]; en=re[en]; c=X[en[:,:3]].mean(1)
at=lambda v:abs(c[:,2]-v)<1e-3
arm=at(ZA)&(c[:,1]>.41)&(c[:,0]>WL-1)&(c[:,1]<100); fl=at(ZF)&(c[:,0]>584.1)&(c[:,1]>13.2)&(c[:,1]<262)&(c[:,0]<599.6); wall=(abs(c[:,0]-599.6)<1e-3)&(c[:,2]<ZF); lip=(abs(c[:,1]-.4)<1e-3)&(c[:,2]<0); weld=lip&(c[:,0]>WL)&(c[:,0]<583)&(c[:,2]<ZA)&(c[:,2]>-6); lip&=~weld; wr=lip&False
ang=fl&(c[:,1]<ANG); fl&=~ang; top=~(arm|fl|ang|wall|lip|weld)
S=dict(P=top,L=lip,D=weld,A=arm,F=fl,G=ang,W=wall); T=dict(P=.8,L=.8,D=2.,A=1.2,F=.8,G=2.,W=.8)
P=lambda f:[i for i,p in enumerate(X) if f(*p)]
ts=set(np.unique(en[top]))
fn=np.unique(en[fl|ang]); an=np.unique(en[arm]); side=[n for n in ts if X[n][0]<.1 or X[n][1]<.5 and X[n][0]<590 or X[n][0]>599.9]
nv=np.cross(X[en[:,1]]-X[en[:,0]],X[en[:,2]]-X[en[:,0]]); ax=np.abs(nv).argmax(1); sg=np.sign(nv[np.arange(len(en)),ax]); en[sg<0]=en[sg<0][:,[0,2,1,5,4,3]]
lock=[n for n in ts if (X[n][0]-10.8)**2+(X[n][1]-20)**2<100]; hk=[[n for n in ts if (X[n][0]-a)**2+(X[n][1]-640)**2<=144] for a in(247,353)]; cor=[n for n in ts if (X[n][0]-590)**2+(X[n][1]-6)**2<=100]
# 걸이 자리 대응 절점 (가장 가까운 것, 같은 격자 크기)
from scipy.spatial import cKDTree
pf=[n for n in fn if 584.1<X[n][0]<588.25 and Y0-.01<X[n][1]<Y1+.01]; pa=[n for n in an if 584.1<X[n][0]<588.25]
d,j=cKDTree(X[pa][:,:2]).query(X[pf][:,:2]); print(name,len(X),'대응 거리 최대',d.max().round(2))
with open(name+'.inp','w') as g:
    w=g.write; GN=side+[n for h in hk for n in h]; NN=len(X)
    w('*NODE\n'); [w(f'{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n') for i,p in enumerate(X)]; [w(f'{NN+i+1},{X[n][0]:.6f},{X[n][1]:.6f},-300.\n') for i,n in enumerate(GN)]
    for s,m in S.items():
        if m.any(): w(f'*ELEMENT,TYPE=S6,ELSET={s}\n'); [w(f'{q+1},'+','.join(str(v+1) for v in en[q])+'\n') for q in np.where(m)[0]]
    k=len(en); J=0; w('*ELEMENT,TYPE=SPRINGA,ELSET=C\n')
    for n in side: k+=1; J+=1; w(f'{k},{NN+J},{n+1}\n')
    w('*ELEMENT,TYPE=SPRINGA,ELSET=U\n')
    for h in hk:
        for n in h: k+=1; J+=1; w(f'{k},{NN+J},{n+1}\n')
    w('*ELEMENT,TYPE=SPRING2,ELSET=K\n')
    for a,q in zip(pf,j): k+=1; w(f'{k},{a+1},{pa[q]+1}\n')
    w('*SPRING,ELSET=C,NONLINEAR\n\n-20.,-2.\n0.,0.\n2.,200.\n*SPRING,ELSET=U,NONLINEAR\n\n-0.4,-200.\n0.,0.\n300.,3.\n*SPRING,ELSET=K\n3,3\n200.\n')
    w('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*PLASTIC\n200,0\n300,0.15\n*DENSITY\n7.85e-9\n')
    for s,m in S.items():
        if m.any(): w(f'*SHELL SECTION,ELSET={s},MATERIAL=S\n{T[s]}\n')
    assert sum(m.sum() for m in S.values())==len(en),'겹친 요소'
    w('*BOUNDARY\n'); [w(f'{NN+i+1},1,3\n') for i in range(len(GN))]; [w(f'{n+1},1,3\n') for n in lock]; w(f'{hk[0][0]+1},1,2\n'); [w(f'{i+1},1,3\n') for i,p in enumerate(X) if p[2]<-60.7]
    w('*NSET,NSET=NU\n'); [w(f'{n+1}\n') for n in cor]
    for s in(10.,FF,0.):
        w('*STEP,NLGEOM,INC=300\n*STATIC\n0.05,1.,1e-7,0.25\n*DLOAD,OP=NEW\nP,GRAV,9810,0,0,-1\n*CLOAD,OP=NEW\n'); [w(f'{n+1},3,{s/len(cor):.6g}\n') for n in cor]
        w('*NODE PRINT,NSET=NU,FREQUENCY=300\nU\n')
        for e,m in S.items():
            if m.any() and e!='W': w(f'*EL PRINT,ELSET={e},FREQUENCY=300\nS,PEEQ\n')
        w('*END STEP\n')
