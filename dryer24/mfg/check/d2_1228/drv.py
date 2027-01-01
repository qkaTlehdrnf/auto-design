# 드라이브 받침: 앞판 y383.5 (x466.5~580, z22.7~290), 왼·아래 턱 21.5, 위 팔 x571~, 아래 턱 고정. 벨트·모터 하중, 선형
import gmsh,numpy as np,sys,subprocess
for t in(3.0,2.5,2.0):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); o=gmsh.model.occ
    w=o.addRectangle(466.5,22.7,0,113.5,267.3); o.synchronize()
    for d,c in gmsh.model.getBoundary([(2,w)],oriented=False):
        a=gmsh.model.getBoundingBox(1,c)
        if abs(a[3]-466.5)<.01 or abs(a[4]-22.7)<.01: o.extrude([(1,c)],0,0,20)
    o.synchronize(); o.fragment(gmsh.model.getEntities(2),[]); o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",7); gmsh.option.setNumber("Mesh.ElementOrder",2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete",1); gmsh.model.mesh.generate(2); gmsh.model.mesh.removeDuplicateNodes()
    nt,X,_=gmsh.model.mesh.getNodes(); X=X.reshape(-1,3); idx={int(k):i for i,k in enumerate(nt)}
    et,_,en=gmsh.model.mesh.getElements(2); en=en[list(et).index(9)].reshape(-1,6); gmsh.finalize()
    m=lambda x,z,r:[i for i,p in enumerate(X) if abs(p[2])<1e-6 and (p[0]-x)**2+(p[1]-z)**2<=r*r]
    def load(F,M,q): # F: (x,z,y) 힘, M: z 방향 힘이 y 로 떨어져 생기는 굽힘 -> z 선형 y 힘
        a=np.array([X[i][1] for i in q]); a=a-a.mean(); k=M/(a*a).sum(); return [(i,F[0]/len(q),F[1]/len(q),k*v+F[2]/len(q)) for i,v in zip(q,a)]
    mo=m(525,125,30); idl=m(545,215,12); T=150.
    # 모터: 자중 57 N (무게중심 뒤 38), 벨트 위로 2T (앞 13.5); 아이들러 축: 아래로 2T*0.5 (앞 15)
    cases=dict(자중3g=[(mo,(0,-171,0),171*38)],벨트=[(mo,(0,2*T,0),2*T*13.5),(idl,(0,-T,0),-T*15)])
    j='drv'; f=open(j+'.inp','w'); f.write('*NODE\n'+''.join(f'{i+1},{p[0]},{p[1]},{p[2]}\n' for i,p in enumerate(X))+'*ELEMENT,TYPE=S6,ELSET=E\n'+''.join(f'{k+1},'+','.join(str(idx[int(n)]+1) for n in e)+'\n' for k,e in enumerate(en))+f'*MATERIAL,NAME=S\n*ELASTIC\n205000,0.3\n*SHELL SECTION,ELSET=E,MATERIAL=S\n{t}\n*BOUNDARY\n'+''.join(f'{i+1},1,3\n' for i,p in enumerate(X) if p[1]<22.71 and abs(p[2])>3)); f.write('*NSET,NSET=I\n'+''.join(f'{i+1}\n' for i in idl)+'*NSET,NSET=M\n'+''.join(f'{i+1}\n' for i in mo))
    for c,L in cases.items():
        f.write('*STEP\n*STATIC\n*CLOAD,OP=NEW\n')
        for q,F,M in L: f.write(''.join(f'{i+1},1,{a:.6g}\n{i+1},2,{b:.6g}\n{i+1},3,{d:.6g}\n' for i,a,b,d in load(F,M,q)))
        f.write('*NODE PRINT,NSET=I\nU\n*NODE PRINT,NSET=M\nU\n*EL PRINT,ELSET=E\nS\n*END STEP\n')
    f.close(); subprocess.run('OMP_NUM_THREADS=1 ccx drv >drv.log',shell=True)
    cur=None; R=[]
    for l in open('drv.dat'):
        if 'time' in l: cur=[]; R.append((l.split()[0],l.split('set')[1].split()[0],cur)); continue
        v=l.split()
        try: q=[float(x) for x in v if "_" not in x]
        except ValueError: continue
        if len(q)>3 and cur is not None: cur.append(q)
    print('t',t,end=' ')
    for k,s,c in R:
        if k[0]=='d':
            y=np.array([X[int(r[0])-1][1] for r in c]); u=np.array([r[3] for r in c]); print(s,'앞뒤 %.3f 기울기 %.3f도'%(np.abs(u).max(),abs(np.degrees(np.polyfit(y,u,1)[0]))),end=' ')
        else: print('응력 %.0f |'%max((.5*((a-b)**2+(b-d)**2+(d-a)**2)+3*(e*e+f_*f_+g*g))**.5 for _,_,a,b,d,e,f_,g in c),end=' ')
    print()
