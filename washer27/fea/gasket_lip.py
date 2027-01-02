"""문 고무 입술: 축대칭, 큰 변형, 접촉. 유리를 16 mm 밀어 닫은 뒤 물 압력을 입술 뒤에 줌. 쓰기: gasket_lip.py <C10 MPa> <입술 눌림 mm> <메시 mm> [압력 kPa]"""
import gmsh,sys,numpy as np,subprocess,os,re
C10,DR,h=map(float,sys.argv[1:4]); PK=float(sys.argv[4]) if len(sys.argv)>4 else 3.5
W=f'/tmp/lip_{C10}_{DR}'; os.makedirs(W,exist_ok=True); os.chdir(W)
g=lambda y:196-(y-10.75)*13/43+.05
G=[(236.2,12.2),(236.2,19.7),(237,19.7),(237,13.6),(241,13.6),(241,22.5),(238,26.5),(235,28.5),(212,30.5),(207,33),(206,36),(206.5,46),(219.9,62.5),(219.9,66),(217.5,66),(217.3,63.2),(204.5,46.7),(204,36),(205,31.6),(211.2,28.6),(229,26.8),(231,25.8),(231.5,24),(229,23),(205,23.2),(196.6-DR,22.8),(192-DR,28.9),(g(28.6)-DR,28.6),(g(20.6)-DR,20.6),(195-DR,19.8),(205,19.9),(229.5,18.6),(229.5,12.2)]
S=-16.0; GL=[(201,-2.75+S),(196,10.75+S),(183,53.75+S),(177,53.75+S),(190,10.75+S),(195,-2.75+S)]
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); m=gmsh.model; o=m.occ
def poly(P):
    p=[o.addPoint(x,y,0) for x,y in P]; l=[o.addLine(p[i],p[(i+1)%len(p)]) for i in range(len(p))]; return o.addPlaneSurface([o.addCurveLoop(l)]),l
sg,lg=poly(G); sl,ll=poly(GL); o.synchronize()
gmsh.option.setNumber('Mesh.MeshSizeMax',h); gmsh.option.setNumber('Mesh.MeshSizeMin',h*.6); m.mesh.generate(2); m.mesh.setOrder(2)
t,X,_=m.mesh.getNodes(); X=X.reshape(-1,3); ix={int(a):i for i,a in enumerate(t)}
def els(s): _,e,n=m.mesh.getElements(2,s); return e[0],n[0].reshape(-1,6).astype(int)
def on(ls): return set(int(a) for l in ls for a in m.mesh.getNodes(1,l,includeBoundary=True)[0])
def faces(s,ls):
    L=on(ls); E,N=els(s); r=[]
    for e,n in zip(E,N):
        for k,(a,b,c) in enumerate(((0,1,3),(1,2,4),(2,0,5))):
            if all(int(n[q]) in L for q in(a,b,c)) and any(all(int(n[q]) in on([l]) for q in(a,b,c)) for l in ls): r.append((int(e),k+1))
    return r
def area(n): a,b,c=(X[ix[int(q)]] for q in n[:3]); return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
fix=on([lg[i] for i in(0,1,2,3,4,31)]); cuff=on([lg[12],lg[13],lg[14]])
lip=faces(sg,[lg[i] for i in(25,26,27,28,29)]); gls=faces(sl,[ll[0],ll[1]]); wet=faces(sg,[lg[i] for i in(23,24,25)])
with open('a.inp','w') as f:
    f.write('*NODE,NSET=NALL\n'); [f.write(f'{int(a)},{x[0]:.6f},{x[1]:.6f},0\n') for a,x in zip(t,X)]
    for nm,s in(('GK',sg),('GL',sl)):
        f.write(f'*ELEMENT,TYPE=CAX6,ELSET={nm}\n'); E,N=els(s)
        for e,n in zip(E,N):
            assert area(n)>0; f.write(f'{int(e)},'+','.join(map(str,n))+'\n')
    for nm,q in(('FIX',fix),('CUFF',cuff),('GLN',set(els(sl)[1].ravel()))): f.write(f'*NSET,NSET={nm}\n'); [f.write(f'{int(a)},\n') for a in q]
    for nm,q in(('SL',lip),('SG',gls)): f.write(f'*SURFACE,NAME={nm}\n'); [f.write(f'{e},S{k}\n') for e,k in q]
    f.write(f'*MATERIAL,NAME=R\n*HYPERELASTIC,NEO HOOKE\n{C10},{.083/C10}\n*MATERIAL,NAME=G\n*ELASTIC\n70000,.2\n*SOLID SECTION,ELSET=GK,MATERIAL=R\n*SOLID SECTION,ELSET=GL,MATERIAL=G\n')
    f.write('*SURFACE INTERACTION,NAME=I\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n20,\n*FRICTION\n.4,1.\n*CONTACT PAIR,INTERACTION=I,TYPE=SURFACE TO SURFACE\nSL,SG\n')
    f.write('*BOUNDARY\nFIX,1,2\nCUFF,1,2\nGLN,1,1\n')
    out='*NODE FILE\nU\n*NODE PRINT,NSET=GLN,TOTALS=ONLY\nRF\n*CONTACT PRINT\nCSTR\n'
    f.write('*STEP,NLGEOM,INC=400\n*STATIC\n.05,1.,1e-6,.05\n*BOUNDARY\nGLN,2,2,16.\n'+out+'*END STEP\n')
    f.write('*STEP,NLGEOM,INC=400\n*STATIC\n.1,1.,1e-6,.2\n*BOUNDARY\nGLN,2,2,16.\n*DLOAD\n'); [f.write(f'{e},P{k},{PK/1000}\n') for e,k in wet]; f.write(out+'*END STEP\n')
r=subprocess.run(['ccx','a'],capture_output=True,text=True); open('log','w').write(r.stdout)
print('끝남','Job finished' in r.stdout, r.stdout.strip().split('\n')[-3:] if 'Job finished' not in r.stdout else '')
U=[];cur=None; steps=[]
for l in open('a.frd'):
    if l.startswith('  100C'): steps.append(float(l[12:24]))
    if l.startswith(' -4  DISP'): cur={}; U.append(cur)
    elif l.startswith(' -4'): cur=None
    elif l.startswith(' -1') and cur is not None: cur[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(2)]
RF=re.findall(r'total force.*?\n\s*\n\s*(\S+)\s+(\S+)\s+(\S+)',open('a.dat').read())
tip=min(on([lg[26]]),key=lambda a:X[ix[a]][0]); tl=sorted(set(a for l in(26,27,28) for a in on([lg[l]])))
cd=open('a.dat').read().split('contact stress')
for i in(next(k for k,s in enumerate(steps) if s>=.999),-1):
    u=U[i]; p=[(X[ix[a]][0]+u[a][0],X[ix[a]][1]+u[a][1]) for a in tl if a in u]
    gap=[(x-(196-(y-10.75)*13/43))*.957 for x,y in p]; blk=cd[i] if i<0 else cd[i+1]
    cp=[float(q.split()[-3]) if len(q.split())>3 else 0 for q in blk.split('\n')[1:] if re.match(r'\s+\d+\s+\d',q)]
    print('단계',round(steps[i],2),'끝점 이동',[round(v,2) for v in u[tip]],'입술 r',round(min(x for x,_ in p),2),'닿은 점 (틈<.05)',sum(g_<.05 for g_ in gap),'/',len(p),'닿은 y',[round(v,1) for v in (min([y for (x,y),g_ in zip(p,gap) if g_<.05] or [0]),max([y for (x,y),g_ in zip(p,gap) if g_<.05] or [0]))],'유리 힘',RF[i] if RF else None)
