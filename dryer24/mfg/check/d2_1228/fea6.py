# 접착 없이 M5 4개로만 다는 닫힌 상자 (겉판 두께 T, 앞 y~7.5, 뒤 y=ZB), 바깥 끝은 옆판 턱을 앞뒤로 무는 포크
# 실제 앞판 모양 (경첩 오목 깊이 5) + 상자 보강판 (두께 T, 앞판 뒤에 둘레를 붙임) + 바깥 혀 + 휘는 옆판 턱
# 인자: 모멘트 N·m, 이름, 보강판 두께 (0 = 지금 CAD: 떨어진 4 mm 조각 + 높이 14 혀), 혀 높이, 턱 덧판
import gmsh,numpy as np,sys
M,name=float(sys.argv[1])*1000,sys.argv[2]; TT,TH,DB=map(float,sys.argv[3:6]); FT=float(sys.argv[6]) if len(sys.argv)>6 else 0; D=5.4; NT=int(sys.argv[8]); TX=float(sys.argv[9]); ZF=7.5; ZB=float(sys.argv[7]) if len(sys.argv)>7 else 16.; SP=2.5; OLD=False
if OLD: TT,TH,ZU,ZL=4.,14.,604.,456.
else: ZU,ZL=628-TH/2,432+TH/2
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); o=gmsh.model.occ; R=o.addRectangle
def pk(side):
    x0,x1=(474.8,560) if side else (40,125.2)
    a,_=o.intersect([(2,o.addDisk(300,530,0,242.5,242.5))],[(2,R(x0,300,0,x1-x0,460))]); a,_=o.cut(a,[(2,o.addDisk(300,530,0,190,190))]); return a
r=[(2,R(0,20,0,600,822))]
cut=[(2,o.addDisk(300,530,0,190,190)),(2,R(159,43,0,282,201)),(2,R(18,693.5,0,129.5,160)),(2,R(226,782,0,357,52)),(2,R(506,64,0,48,28))]
fr,_=o.cut(r,cut+pk(0)+pk(1)); o.synchronize()
def ext(ents,h,test=lambda a:True):
    for d,c in gmsh.model.getBoundary(ents,oriented=False,combined=True):
        a=gmsh.model.getBoundingBox(1,abs(c))
        if test(a): o.extrude([(1,abs(c))],0,0,h)
e=lambda a,i,v:abs(a[i]-v)<.5 and abs(a[i+3]-v)<.5
ext(fr,13,lambda a:e(a,0,0) or e(a,0,600)); ext(fr,10,lambda a:(e(a,1,842) and a[0]>140) or (a[0]>158 and a[3]<442 and a[1]>42 and a[4]<245))
for s in(0,1):
    p=pk(s); o.synchronize(); ext(p,D); o.translate(p,0,0,D)
p1=[(2,R(506,z,D,35,66)) for z in(432,562)]; bar=[(2,R(512.5,444,D,29,172))]
disc=o.addDisk(300,530,D,242.5,242.5)
def outl(h):
    a=[(2,R(506,432,h,77,196))]; a,_=o.cut(a,[(2,R(490,498,h,72,64))]); return a
pf=outl(ZF); pb=outl(ZB); o.synchronize(); ext(pf,ZB-ZF)
tp=[(2,R(506,z,ZF,35,66)) for z in(432,562)]; R(583,432,ZF,9,TH); TE=[628-60+20*i if i>=0 else 0 for i in range(3-NT,3)]; TE=[568+20*i for i in range(3-NT,3)]; [R(583,z,ZF,9,9) for z in TE]
LT=[1060-z-9 for z in TE]; TL=[432+20*i for i in range(NT)]
fl0=[(2,R(584.2,300,SP,13.8,460))]
no=[(2,R(584.2,z+9,SP,9.6,11)) for z in TE+TL]
fl0,_=o.cut(fl0,no)
if DB:
    d0=[(2,R(584.2,395,SP,13.8,270))]; d0,_=o.cut(d0,[(2,R(584.2,z+9,SP,9.6,11)) for z in TE+TL])
o.synchronize(); o.fragment(gmsh.model.getEntities(2),[]); o.synchronize()
com=lambda t:gmsh.model.occ.getCenterOfMass(2,t)
for d,c in gmsh.model.getEntities(1):
    a=gmsh.model.getBoundingBox(1,c)
    if e(a,0,598) and abs(a[2]-SP)<.01 and abs(a[5]-SP)<.01: o.extrude([(1,c)],0,0,120)
o.synchronize()
f=gmsh.model.mesh.field; b=f.add("Box"); [f.setNumber(b,k,v) for k,v in dict(VIn=4,VOut=22,XMin=500,XMax=601,YMin=420,YMax=640,ZMin=-1,ZMax=20,Thickness=70).items()]; f.setAsBackgroundMesh(b)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary",0); gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); idx={int(t):i for i,t in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(2); en=en[list(et).index(9)].reshape(-1,6); en=np.array([[idx[int(n)] for n in q] for q in en]); gmsh.finalize()
en=en[np.unique(np.sort(en,1),axis=0,return_index=True)[1]]
# 앞판과 이어지지 않은 조각은 옆판뿐이어야 함
used=np.unique(en); re=-np.ones(len(X),int); re[used]=range(len(used)); X=X[used]; en=re[en]; c=X[en[:,:3]].mean(1); r=np.hypot(c[:,0]-300,c[:,1]-530)
at=lambda v:abs(c[:,2]-v)<1e-3
side=at(SP)&(c[:,0]>584); wall=(abs(c[:,0]-598)<1e-3)&(c[:,2]>SP); dbl=side&(abs(c[:,1]-530)<135) if DB else side&False
fl=at(D)&(r<242.6)&(c[:,0]>300); inb=(c[:,0]>512.5)&(c[:,0]<541.5)&(c[:,1]>444)&(c[:,1]<616)&fl
inp=fl&(c[:,0]>506)&(c[:,0]<541)&(((c[:,1]>432)&(c[:,1]<498))|((c[:,1]>562)&(c[:,1]<628)))
bar=inb; base=inp&~inb
box=(c[:,2]>ZF-.01)&(c[:,0]>505)&(c[:,0]<592.1)&(c[:,2]<ZB+.01)&(c[:,1]>431)&(c[:,1]<629)&~wall&~side
tng=box&at(ZF)&(c[:,0]>583)
nutp=box&at(ZF)&(c[:,0]<541)&((c[:,1]<498)|(c[:,1]>562)); box&=~(nutp|tng)
base=base&False; foot=side&False
pan=~(bar|box|nutp|tng|side|wall)
import collections
# 떨어진 덧판: 같은 모양을 1.0 뒤에 하나 더, 누를 때만 닿고 리벳 네 자리만 묶음
OF=(.8+DB)/2; DN=np.unique(en[dbl]); mp={int(n):len(X)+i for i,n in enumerate(DN)}; X=np.vstack([X,X[DN]+[0,0,OF]]); n0=len(en)
en=np.vstack([en,np.vectorize(mp.get)(en[dbl])]); K=len(en)-n0; ex=lambda a:np.r_[a,np.zeros(K,bool)]
leaf=np.r_[np.zeros(n0,bool),np.ones(K,bool)]; c=X[en[:,:3]].mean(1)
pan,bar,box,nutp,tng,side,wall,foot,fl,dbl=map(ex,(pan,bar,box,nutp,tng,side,wall,foot,fl,dbl))
pn=set(np.unique(en[pan|foot])); sn=set(np.unique(en[side])); bx=set(np.unique(en[box|nutp|tng]))
assert not(sn&(pn|bx)); print(name,'절점',len(X),'보강',box.sum(),'오목 바닥',fl.sum(),'덧판',dbl.sum())
eq=[]
def tie(src,elset,dofs=(3,),skip=False):
    E=np.where(elset)[0]
    for n in src:
        for q in E:
            if abs(c[q]-X[n])[:2].max()>16: continue
            A=X[en[q][:3]][:,:2]; T=np.array([A[0]-A[2],A[1]-A[2]]).T; l=np.linalg.solve(T,X[n][:2]-A[2]); L=[*l,1-l.sum()]
            if min(L)>-1e-6:
                N=[L[0]*(2*L[0]-1),L[1]*(2*L[1]-1),L[2]*(2*L[2]-1),4*L[0]*L[1],4*L[1]*L[2],4*L[2]*L[0]]; [eq.append([(n,d,1.)]+[(en[q][k],d,-v) for k,v in enumerate(N) if abs(v)>1e-9]) for d in dofs]; break
        else:
            if not skip: raise SystemExit('짝 없음')
up=[n for n in bx if 585<=X[n][0]<=592.01 and X[n][1]>min(TE)-.01 and abs(X[n][2]-ZF)<1e-3]; tie(up,leaf)
RV=[(591.,z) for z in(414,512,548,646)]; rn=[n for n in DN if any(np.hypot(X[n][0]-a,X[n][1]-b)<4.6 for a,b in RV)]; print('리벳 절점',len(rn)); [eq.append([(mp[int(n)],d,1.),(n,d,-1.)]) for n in rn for d in(1,2,3)]
lo=[n for n in bx if 585<=X[n][0]<=592.01 and abs(X[n][1]-ZL)<=TH/2+.01 and abs(X[n][2]-ZF)<1e-3]; tie(lo,side,(3,),True)
for x,z in((523,606),(523,454),(528,575),(528,485)): tie([n for n in bx if abs(X[n][2]-ZF)<1e-3 and (X[n][0]-x)**2+(X[n][1]-z)**2<=5.6**2],bar|(fl),(1,2,3))
near=lambda x,z,r:[i for i in pn if abs(X[i][2])<1e-6 and (X[i][0]-x)**2+(X[i][1]-z)**2<=r*r]
q=sorted(np.unique(en[bar])); a=np.array([X[i][1]-530 for i in q]); a-=a.mean(); k=M/(a*a).sum()
DE=sorted((n for n in q if abs(X[n][0]-512.5)<.1),key=lambda n:X[n][1]); D0,D1=DE[0],DE[-1]
with open(name+'.inp','w') as g:
    w=g.write; w('*NODE\n'); [w(f'{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n') for i,p in enumerate(X)]
    sets=dict(P=pan,N=nutp,Q=tng,B=bar,T=box,F=side,G=leaf,W=wall)
    for s,m in sets.items():
        if m.any(): w(f'*ELEMENT,TYPE=S6,ELSET={s}\n'); [w(f'{j+1},'+','.join(str(v+1) for v in en[j])+'\n') for j in np.where(m)[0]]
    w('*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*PLASTIC\n200,0\n300,0.15\n*MATERIAL,NAME=H\n*ELASTIC\n205000,0.3\n*PLASTIC\n355,0\n470,0.12\n*MATERIAL,NAME=E\n*ELASTIC\n205000,0.3\n')
    for s,m,t in(('P','S',.8),('B','E',5.8),('N','H',TT+3),('Q','H',TT+TX),('T','H',TT),('F','S',.8),('G','S',DB),('W','S',.8)):
        if sets[s].any(): w(f'*SHELL SECTION,ELSET={s},MATERIAL={m}\n{t}\n')
    w('*ELEMENT,TYPE=SPRINGA,ELSET=CC\n'); [w(f'{len(en)+i+1},{n+1},{mp[int(n)]+1}\n') for i,n in enumerate(m for m in DN if m not in set(rn))]
    w('*SPRING,ELSET=CC,NONLINEAR\n\n-900.,-0.3\n0.,0.\n5.,5.\n')
    for t in eq: w(f'*EQUATION\n{len(t)}\n'); [w(','.join(f'{n+1},{d},{v:.8f}' for n,d,v in t[i:i+4])+'\n') for i in range(0,len(t),4)]
    w('*BOUNDARY\n')
    for i,p in enumerate(X):
        if abs(p[0]-598)<1e-3 and p[2]>SP+119.9: w(f'{i+1},1,3\n')
        if abs(p[2])<1e-6 and p[1]>841.9 and p[0]>150: w(f'{i+1},3,3\n')
    import os
    for z in(() if os.environ.get("NOL") else (ZL,ZU)): [w(f"{n+1},3,3\n") for n in near(13,z,10)]
    for x,z in((12,100),(588,100),(60,50)): [w(f'{n+1},1,3\n') for n in near(x,z,14)]
    skn=lambda z:[n for n in pn if abs(X[n][2])<1e-6 and 581<X[n][0]<593 and abs(X[n][1]-z)<30]
    for s,m in(('ND',[D0,D1]),('NU',up),('NL',lo),('SU',skn(ZU)),('SL',skn(ZL))): w(f'*NSET,NSET={s}\n'); [w(f'{n+1}\n') for n in m]
    for F in(1.,0.):
        w('*STEP,NLGEOM,INC=120\n*STATIC\n0.2,1.,1e-5,0.5\n*CLOAD,OP=NEW\n'); [w(f'{n+1},3,{-F*k*v:.8g}\n') for n,v in zip(q,a)]
        w('*NODE PRINT,NSET=ND,FREQUENCY=200\nU\n*NODE PRINT,NSET=NU,FREQUENCY=200\nU\n*NODE PRINT,NSET=NL,FREQUENCY=200\nU\n*NODE PRINT,NSET=SU,FREQUENCY=200\nU\n*NODE PRINT,NSET=SL,FREQUENCY=200\nU\n')
        for s in sets:
            if sets[s].any() and s!='B': w(f'*EL PRINT,ELSET={s},FREQUENCY=200\nS,PEEQ\n')
        w('*END STEP\n')
