"""바닥판 조각 (x440~597, y185~385, 네 변 받침) 위에서 본 덮개 떨림과 100 N 처짐. 인자: 이름 old|new|new+ [셋째 나사] [집게 기둥]"""
import cadquery as cq,gmsh,numpy as np,subprocess,sys
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;name,mode=sys.argv[1],sys.argv[2]
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
pan=bx(440,597,185,385,20,21.2)
def bead(p,y,x0=468):
    p=p.cut(bx(x0+1.2,586.8,y+1.2,y+8.8,19,21.3)).fuse(bx(x0,588,y,y+10,21.1,24.2).cut(bx(x0+1.2,586.8,y+1.2,y+8.8,21,23)));return p
for y in((220,260,300,340) if mode=='old' else (220,)): pan=bead(pan,y)
if mode=='new+':   # 대신 x553~588 에 앞뒤 비드 하나
    y0,y1,x0,x1=245,372,556,568
    pan=pan.cut(bx(x0+1.2,x1-1.2,y0+1.2,y1-1.2,19,21.3)).fuse(bx(x0,x1,y0,y1,21.1,24.2).cut(bx(x0+1.2,x1-1.2,y0+1.2,y1-1.2,21,23)))
s=pan
if mode!='old':
    DZ=-214;H=float(sys.argv[5]);top=256.4+DZ;tc=1.5;g=21.3
    foot=bx(455.5,545,232,342,g,23.3).cut(bx(467.5,546,231,258,20,24))
    hat=bx(490,540,300,340,23.2,top).cut(bx(490+tc,540-tc,299,341,23.1,top-tc)).fuse(bx(480,491,300,340,23.2,23.3+tc)).fuse(bx(539,545,300,340,23.2,23.3+tc))
    SC=((476,276),(540,276))+(((476,334),) if len(sys.argv)>3 else ())
    s=s.fuse(foot).fuse(hat)
    for x,y in SC: s=s.fuse(cq.Solid.makeCylinder(5,.3,V(x,y,21.1),V(0,0,1)))
    s=s.fuse(bx(455.5,467.5,232,233,21.1,21.4))
    cap=cq.importers.importStep('/root/mfg/check/drum/capillary_cap_placed.step').val().translate(V(0,0,-214))
    if 'K' in sys.argv: s=s.fuse(bx(497.5,499,287.9,300.1,23.2,42)).fuse(bx(527,528.5,287.9,300.1,23.2,42))
    s=s.fuse(cq.Solid.makeCylinder(10,.7,V(515,320,top-.05),V(0,0,1))).fuse(cap)
    if len(sys.argv)>4:   # 다리 집게 기둥
        pass
    if 'M' in sys.argv[4:] or 'N' in sys.argv[4:]:   # 받침판에 점용접한 ㄷ 자 기둥 1.5 + 수지 집게 막대
        w,dp=(16,10) if 'M' in sys.argv[4:] else (16,16);xa,xb=513-w/2,513+w/2
        s=s.fuse(bx(xa,xb,288-dp,288,23.2,H).cut(bx(xa+1.5,xb-1.5,289.5-dp,289,23,H+1))).fuse(bx(xa-12,xb+12,282-dp,288,23.2,24.8)).fuse(bx(483,545,288-.05,302,H-8,H))
print(mode,'덩이',len(s.Solids()))
cq.exporters.export(cq.Workplane(s),name+'.step')
gmsh.initialize();gmsh.option.setNumber("General.Terminal",0);gmsh.model.occ.importShapes(name+'.step');gmsh.model.occ.synchronize()
for k,v in(("Mesh.MeshSizeMax",7),("Mesh.ElementOrder",2),("Mesh.Algorithm3D",1)): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3);gmsh.model.mesh.removeDuplicateNodes()
nt,X,_=gmsh.model.mesh.getNodes();X=X.reshape(-1,3);ix={int(a):i+1 for i,a in enumerate(nt)}
et,_,en=gmsh.model.mesh.getElements(3);en=en[list(et).index(11)].reshape(-1,10);gmsh.finalize();C=np.array([[ix[int(n)] for n in e] for e in en]);use=np.unique(C)
P=X[C[:,:4]-1];cen=P.mean(1);vol=np.abs(np.linalg.det(P[:,1:]-P[:,:1]))/6
tp=1e9 if mode=='old' else top
bar=(cen[:,1]>288)&(cen[:,2]>150);st=((cen[:,2]<tp)|((cen[:,1]<288)&(np.abs(cen[:,0]-513)<30)))&~bar;print('막대 g',vol[bar].sum()*1.5e-3);r=np.hypot(cen[:,0]-515,cen[:,1]-320);post=(~st)&(cen[:,2]<150)&(r>14)&(r<22)&(cen[:,2]>tp+6.6);r2=1.5e-9+(23e-6/vol[post].sum() if post.any() else 0)
def head():
    W('*NODE\n');[W('%d,%.5f,%.5f,%.5f\n'%(i,*X[i-1])) for i in use];C2=C[:,[0,1,2,3,4,5,6,7,9,8]]
    for lab,m,E,q,nu in(('S',st,206000,7.85e-9,.3),('P',~st&~post&~bar,4500,1.5e-9,.38),('B',bar,4500,float(sys.argv[6])*1e-6/max(vol[bar].sum(),1),.38),('Q',post,4500,r2,.38)):
        if m.any(): W(f'*ELEMENT,TYPE=C3D10,ELSET={lab}\n');[W('%d,%s\n'%(k+1,','.join(map(str,C2[k])))) for k in np.where(m)[0]];W(f'*MATERIAL,NAME=M{lab}\n*ELASTIC\n{E},{nu}\n*DENSITY\n{q:.6g}\n*SOLID SECTION,ELSET={lab},MATERIAL=M{lab}\n')
    U=X[use-1];f=((U[:,0]<440.1)|(U[:,0]>596.9)|(U[:,1]<185.1)|(U[:,1]>384.9))&(U[:,2]<20.1)
    W('*BOUNDARY\n');[W(f'{n},1,3\n') for n in use[f]];return U
LP=((560,325),(505,245),(505,360))
with open(name+'.inp','w') as g:
    W=g.write;U=head();L=[int(use[np.argmin((U[:,0]-x)**2+(U[:,1]-y)**2+9*(U[:,2]-20)**2)]) for x,y in LP]
    for n in L: W(f'*STEP\n*STATIC\n*CLOAD,OP=NEW\n{n},3,-100\n*NSET,NSET=O{n}\n{n}\n*NODE PRINT,NSET=O{n}\nU\n*END STEP\n')
    W('*STEP\n*FREQUENCY\n4\n*END STEP\n')
subprocess.run(['ccx',name],stdout=open(name+'.log','w'))
L2=[l.split() for l in open(name+'.dat')];print(sys.argv[2:],len(en),'100 N 처짐',[(p,round(float(c[3]),3)) for p,c in zip(LP,[c for c in L2 if len(c)==4 and c[0].isdigit()])],'Hz',[round(float(c[3]),1) for c in L2 if len(c)==5 and c[0].isdigit()][:4],flush=True)
