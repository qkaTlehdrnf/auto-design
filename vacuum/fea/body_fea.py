"""구조 해석: 몸통(흡입머리+몸통+손잡이 반쪽 둘) 과 팬. python3 body_fea.py body|imp  (gmsh C3D10 + CalculiX)
body: 손잡이 아래 60 mm 를 쥠(고정), 봉 소켓에 바닥헤드+봉이 수평으로 매달린 힘 x 3 (휘두름). 플랜지 면은 0.25 mm 떼어 나사 자리로만 이어지게 함(보수적).
imp: 110,000 rpm (정격 최고 95,000 의 1.16배), 그리고 고유 진동."""
import sys,os,math,json,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq, gmsh
K=sys.argv[1]; MH=679   # 바닥헤드 g (10판)
if K=='body': import build_cad as b
D=os.path.expanduser('~/w/v22/fea_'+K); os.makedirs(D,exist_ok=True); os.chdir(D)
W=lambda n:cq.Workplane(obj=b.P[n]['s'])
if K=='body':
    c=W('chassis'); r=b.ring(56,51.8,49.9,50.25).union(b.ring(52.15,50.8,50,60))      # 11판: 몸통 밑면은 떼고 옆 나사 여섯 (강철, 속을 채움) 으로만 이음
    scr=None
    for a in b.AS1:
        q=b.cylx(1.45,45.8,54,0,54.6).union(b.cylx(3.5,53.5,54.7,0,54.6)).rotate((0,0,0),(0,0,1),a); scr=q if scr is None else scr.union(q)
    s=W('head').union(W('neck').cut(b.cyl(55.9,-5,80)).cut(b.duct(2.9).intersect(b.box(30,100,-60,38.6,2.1,51.7)))).union(W('neck_glue').cut(b.cyl(56.5,-5,80))).union(c.cut(r)).union(scr)   # 11판: 목은 볼 둘의 접착면과 앞 소켓 둘레에서만 붙음, 원통 쪽은 0.3 떨어짐
    s=s.union(W('rear_L').union(W('rear_R'))); h=(1.0,6.0); M=dict(E=2600,nu=.38,rho=1.15e-9)
else:
    s=cq.importers.importStep(os.path.expanduser('~/w/v/imp.step')); h=(.28,.9); M=dict(E=71000,nu=.33,rho=2.81e-9)  # 7075-T6. 무강화 PEEK (E 3900) 는 최대 142 MPa, 바깥 0.223 mm 늘어 탈락
v=s.val(); v=max(v.Solids(),key=lambda q:q.Volume()); print('덩이',len(s.val().Solids()),round(v.Volume())); cq.exporters.export(cq.Workplane(obj=v),'g.step')
def mk(vin,cv,mn,hm,al=6):
    gmsh.initialize(); o=gmsh.option.setNumber; o('General.Verbosity',0); o('General.NumThreads',1); gmsh.model.occ.importShapes('g.step'); gmsh.model.occ.synchronize()
    o('Mesh.MeshSizeMin',mn); o('Mesh.MeshSizeMax',hm); o('Mesh.MeshSizeFromCurvature',cv); o('Mesh.Algorithm3D',1); o('Mesh.ElementOrder',2); o('Mesh.SecondOrderLinear',1)
    if K=='body':   # 얇은 이음매에서 표면이 겹치므로 그 둘레만 잘게
        o('Mesh.Algorithm',al); o('Mesh.AngleToleranceFacetOverlap',.01); f=gmsh.model.mesh.field.add('Box')
        for k_,v_ in dict(VIn=vin,VOut=hm,XMin=-74,XMax=-46,YMin=-45,YMax=45,ZMin=52,ZMax=175,Thickness=6).items(): gmsh.model.mesh.field.setNumber(f,k_,v_)
        f2=gmsh.model.mesh.field.add('Box')     # 11판: 목과 원통 사이 0.3 틈 둘레
        for k_,v_ in dict(VIn=1.8,VOut=hm,XMin=33,XMax=60,YMin=-45,YMax=45,ZMin=-2,ZMax=56,Thickness=8).items(): gmsh.model.mesh.field.setNumber(f2,k_,v_)
        f3=gmsh.model.mesh.field.add('Box')
        for k_,v_ in dict(VIn=1.5,VOut=hm,XMin=-57,XMax=57,YMin=-57,YMax=57,ZMin=47,ZMax=60,Thickness=8).items(): gmsh.model.mesh.field.setNumber(f3,k_,v_)
        FX=[]
        if os.environ.get('FINE'):      # 메시 확인: 힘이 몰리는 두 자리만 잘게
            for bx in (((-98,-84,11,16,66,82),(-98,-84,-16,-11,66,82)) if os.environ.get('BX')=='h' else ((47,58,8,17,38,47),(38,46,-41,-35,1.5,13),(51,55.2,-4.5,4.5,51,58))):
                q_=gmsh.model.mesh.field.add('Box'); FX.append(q_)
                for k_,v_ in zip(('XMin','XMax','YMin','YMax','ZMin','ZMax'),bx): gmsh.model.mesh.field.setNumber(q_,k_,v_)
                for k_,v_ in dict(VIn=float(os.environ['FINE']),VOut=hm,Thickness=6).items(): gmsh.model.mesh.field.setNumber(q_,k_,v_)
        fm=gmsh.model.mesh.field.add('Min'); gmsh.model.mesh.field.setNumbers(fm,'FieldsList',[f,f2,f3]+FX); f=fm
        gmsh.model.mesh.field.setAsBackgroundMesh(f)
    gmsh.model.mesh.generate(3)
for pm in ([(1.4 if not os.environ.get('FINE') else 1.9,13,1.1 if not os.environ.get('FINE') else float(os.environ['FINE'])*.8,6.,5),(1.3,14,1.0,6.,1),(1.1,16,.9,5.,6),(1.3,20,1.0,4.,5)] if K=='body' else [(0,14,.28,.9)]):
    try: mk(*pm); print('메시',pm); break
    except Exception as e: print(pm,e,flush=True); gmsh.finalize()
gmsh.model.mesh.optimize('Netgen'); nt,xyz,_=gmsh.model.mesh.getNodes(); X=np.zeros((int(nt.max())+1,3)); X[nt]=xyz.reshape(-1,3)
et,el,en=gmsh.model.mesh.getElements(3); en=en[list(et).index(11)].reshape(-1,10).astype(int)[:,[0,1,2,3,4,5,6,7,9,8]]; gmsh.finalize()
used=np.unique(en); print('절점',len(used),'요소',len(en),flush=True)
with open('m.inp','w') as f:
    f.write('*NODE,NSET=NA\n'); [f.write('%d,%.10g,%.10g,%.10g\n'%(i,*X[i])) for i in used]
    f.write('*ELEMENT,TYPE=C3D10,ELSET=EA\n'); [f.write('%d,%s,\n%s\n'%(i+1,','.join(map(str,e[:9])),e[9])) for i,e in enumerate(en)]
    f.write(f'*MATERIAL,NAME=M\n*ELASTIC\n{M["E"]},{M["nu"]}\n*DENSITY\n{M["rho"]}\n*SOLID SECTION,ELSET=EA,MATERIAL=M\n')
    P=X[used]; S=lambda n,m:f.write(f'*NSET,NSET={n}\n'+''.join(f'{i},\n' for i in used[m]))
    if K=='body':
        S('FIX',(P[:,0]<-90)&(P[:,2]<35)&(P[:,2]>-26)); m=(P[:,0]>b.NX+20)&(abs(np.hypot(P[:,1],P[:,2]-b.ZW)-17.25)<.1); S('LD',m)
        q=used[m]; x0=X[q,0].mean(); Fz=-(MH+264)*9.81e-3*3; Mom=(MH*.001*9.81*(905-x0)+264e-3*9.81*(450-x0))*3; zz=X[q,2]-X[q,2].mean(); xx=X[q,0]-x0; n=len(q)
        k=Mom/((zz**2).sum()+(xx**2).sum()); print('하중 N',round(Fz,1),'모멘트 Nmm',round(Mom),'절점',n)
        f.write('*BOUNDARY\nFIX,1,3\n*STEP\n*STATIC\n*CLOAD\n'); [f.write(f'{i},3,{Fz/n-k*a:.6g}\n{i},1,{k*c_:.6g}\n') for i,a,c_ in zip(q,xx,zz)]
        f.write('*NODE FILE\nU\n*EL FILE\nS\n*NODE PRINT,NSET=FIX,TOTALS=ONLY\nRF\n*END STEP\n')
    else:
        S('FIX',np.hypot(P[:,0],P[:,1])<2.005); w=110000*2*math.pi/60
        f.write(f'*BOUNDARY\nFIX,1,3\n*STEP\n*STATIC\n*DLOAD\nEA,CENTRIF,{w*w:.6g},0.,0.,0.,0.,0.,1.\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n*STEP\n*FREQUENCY\n12\n*NODE FILE\nU\n*END STEP\n')
if K=='body': print('m.inp 씀, body_solve.py 로 풀 것'); sys.exit()
subprocess.run('OMP_NUM_THREADS=2 ccx m > log 2>&1',shell=True)
# 결과 읽기
def frd(name):
    out=[];cur=None
    for l in open('m.frd',errors='ignore'):
        if l[:3]==' -4': cur={} if l.split()[1]==name else None; 
        elif l[:3]==' -1' and cur is not None: cur[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range((len(l.rstrip())-13)//12)]
        elif l[:3]==' -3' and cur is not None: out.append(cur); cur=None
    return out
ST=frd('STRESS')[0]; U=frd('DISP')[0]; ids=np.array(sorted(ST)); s=np.array([ST[i] for i in ids]); vm=np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3]**2+s[:,4]**2+s[:,5]**2))
um=max(np.linalg.norm(U[i]) for i in U); o=np.argsort(-vm); P=X[ids]; res=dict(절점=len(used),요소=len(en),최대응력=round(vm.max(),1),p999=round(float(np.percentile(vm,99.9)),1),최대변위=round(um,3),뜨거운곳=[])
pk=[]
for i in o[:4000]:
    if all(np.linalg.norm(P[i]-P[j])>8 for j in pk): pk.append(i); res['뜨거운곳'].append([round(float(vm[i]),1)]+[round(float(v),1) for v in P[i]])
    if len(pk)>7: break
if K=='imp':
    fr=[float(l.split()[3]) for l in open('m.dat') if len(l.split())==5 and l.split()[0].isdigit()]; res['고유진동Hz']=[round(x) for x in fr[:12]]; res['rpm110000']=True
    rr=np.hypot(P[:,0],P[:,1]); res['바깥둘레_반경늘어남mm']=round(float(max((U[i][0]*X[i][0]+U[i][1]*X[i][1])/max(1e-9,math.hypot(*X[i][:2])) for i in ids)),4)
else: res['반력']=[l.strip() for l in open('m.dat') if l.strip()][-1]
np.savez('res.npz',ids=ids,vm=vm,X=X,en=en,U=np.array([U[i] for i in ids]))
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)) if os.path.isabs(__file__) else '/mnt/project-files/vacuum/fea',f'{K}.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(res,ensure_ascii=False))
