"""여덟째 판: 스프링 받이 혀가 달린 뒤 고리 판 (cradle) 과 기둥의 응력 (gmsh + ccx, 선형). 인자: 이름 경우"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;name,case=sys.argv[1:3]
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
def solve(s,fix,loads,ms,locs=()):
    cq.exporters.export(cq.Workplane(s),name+'.step')
    gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);gmsh.model.occ.importShapes(name+'.step');gmsh.model.occ.synchronize()
    for k,v in(("Mesh.MeshSizeMax",ms),("Mesh.ElementOrder",2),("Mesh.SecondOrderLinear",1),("Mesh.Algorithm3D",1)): gmsh.option.setNumber(k,v)
    gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes();nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(a):i for i,a in enumerate(nt)}
    et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();C=np.array([[ix[int(n)] for n in e] for e in en]);use=np.unique(C);U=X[use]
    with open(name+'.inp','w') as g:
        W=g.write;W('*NODE,NSET=ALL\n');[W('%d,%.5f,%.5f,%.5f\n'%(i+1,*X[i])) for i in use];W('*ELEMENT,TYPE=C3D10,ELSET=E\n');[W('%d,%s\n'%(k+1,','.join(str(v+1) for v in e[[0,1,2,3,4,5,6,7,9,8]]))) for k,e in enumerate(C)]
        W('*MATERIAL,NAME=S\n*ELASTIC\n206000,.3\n*SOLID SECTION,ELSET=E,MATERIAL=S\n*BOUNDARY\n')
        for sel,d in fix:
            n=use[sel(U)];print('고정 절점',len(n));[W(f'{i+1},{a}\n') for i in n for a in d]
        W('*STEP\n*STATIC\n*CLOAD\n')
        for sel,F in loads:
            n=use[sel(U)];print('힘 절점',len(n),F);[W(f'{i+1},{a+1},{F[a]/len(n):.5f}\n') for i in n for a in range(3) if F[a]]
        W('*NODE FILE\nU,RF\n*EL FILE\nS\n*END STEP\n')
    subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
    u={};st={};rf={};m=None
    for l in open(name+'.frd'):
        if l.startswith(' -4'): m=l.split()[1]
        elif l.startswith(' -1') and m in('DISP','STRESS','FORC'):
            {'DISP':u,'STRESS':st,'FORC':rf}[m][int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(6 if m=='STRESS' else 3)]
    I=np.array(list(st));T=np.array(list(st.values()));vm=np.sqrt(.5*((T[:,0]-T[:,1])**2+(T[:,1]-T[:,2])**2+(T[:,2]-T[:,0])**2)+3*(T[:,3]**2+T[:,4]**2+T[:,5]**2));P=X[I-1];ok=np.ones(len(I),bool)
    for c,r in locs: ok&=np.linalg.norm(P-np.array(c),axis=1)>r
    o=np.argsort(-np.where(ok,vm,0));pk=[]
    for i in o:
        if all(np.linalg.norm(P[i]-P[j])>10 for j in pk): pk.append(i)
        if len(pk)==5: break
    print(name,sys.argv[2:],'요소',len(C),'응력',[(round(float(vm[i])),[round(float(v)) for v in P[i]]) for i in pk],'최대 움직임',round(max(np.linalg.norm(v) for v in u.values()),2),flush=True);return rf,X
if case.startswith('c'):   # 뒤 고리 판: 혀에 659 N 아래로
    s=cq.importers.importStep(D+'drum_motor_cradle.step').val()
    if 'f' in case: s=s.fuse(bx(531,563,513,515,112,146))             # 혀 살과 판 사이를 메움
    if '3' in case: s=s.fuse(s.intersect(bx(400,600,512.9,514,40,160)).translate(V(0,-1,0)))   # 판 전체 3.0 (앞으로 1)
    if 't' in case: s=s.fuse(bx(531,534,514.9,529,122,142))                    # 혀를 아래로 30 까지
    if 'e' in case: s=s.cut(bx(518,532,510,516,86,117))                        # 전장 11-10절 파냄
    print('덩이',len(s.Solids()))
    if 'n' in case:   # 아홉째 판 그림 그대로 + 나사 자리 (545,101)
        ycy=lambda x,z,r:cq.Solid.makeCylinder(r,3,V(x,512,z),V(0,1,0))
        s=cq.importers.importStep(D+'drum_motor_cradle.step').val().fuse(ycy(546,100,4)).clean().cut(cq.Solid.makeCylinder(3,9,V(545,510,101),V(0,1,0)));print('덩이',len(s.Solids()))
    th=lambda U:(U[:,2]>152.5)&(np.abs(U[:,0]-532.5)<1.6)&(U[:,1]>522)
    B=[(550,147),(545,101),(540,86),(505,88)] if 'n' in case else [(550,147),(546,100),(540,86),(505,88)] if 'e' in case else [(552,147),(552,100),(530,83),(505,88)]                       # 모터 뒤 면 M5 + 통 8 (제안)
    rf,X=solve(s,[(lambda U:np.min([np.hypot(U[:,0]-x,U[:,2]-z) for x,z in B],axis=0)<5.5,(1,2,3)),(lambda U:(np.hypot(U[:,0]-575,U[:,2]-140)<6.3)&(U[:,2]<136),(1,3))],[(th,(0,0,-659))],4)
    for x,z in B+[(575,140)]:
        q=[v for k,v in rf.items() if np.hypot(X[k-1][0]-x,X[k-1][2]-z)<(6.4 if x==575 else 5.6)];f=np.sum(q,0);print('  반력',(x,z),np.round(f),'판 안',round(float(np.hypot(f[0],f[2]))))
if case.startswith('p'):   # 기둥: 고정 다리 힘 + 핀 반력
    s=cq.importers.importStep(D+'motor_swing_post.step').val();zc=104 if 'h' in case else 100
    tri=lambda y0,y1,x0,x1,h0,h1:cq.Workplane('XZ',origin=(0,y1,0)).polyline([(x0,23.5),(x1,23.5),(x1,h1),(x0,h0)]).close().extrude(y1-y0).val()
    if 'g' in case: s=s.fuse(tri(568,571,533,572,30,70))                          # 왼쪽 세로 살 (뒤)
    if 'w' in case: s=s.fuse(bx(584.9,594,588,591,92,152)).fuse(tri(568,571,533,572,30,70)).fuse(cq.Workplane('YZ',origin=(582,0,0)).polyline([(555,23.5),(569,23.5),(569,75),(555,40)]).close().extrude(3).val())   # 뒤 벽 넓힘, 왼 살, 오른 살 앞으로
    if 'G' in case: s=s.fuse(tri(515.5,518,533,566,30,60))                        # 앞벽 왼쪽 살
    F=28000/(140-zc);B=[(527,540),(527,572),(578,550),(577,505)]
    solve(s,[(lambda U:(np.min([np.hypot(U[:,0]-x,U[:,1]-y) for x,y in B],axis=0)<6.5)&(U[:,2]<24.4),(1,2,3))],
      [(lambda U:(U[:,0]>587.5)&(U[:,2]>zc-3)&(U[:,2]<zc+3)&(U[:,1]>576),(-F,0,0)),(lambda U:(np.hypot(U[:,0]-575,U[:,2]-140)<6.4)&(U[:,1]>587),(F,0,0)),(lambda U:(np.hypot(U[:,0]-575,U[:,2]-140)<6.4)&(U[:,1]<519),(0,0,659-28000/48))],5)
