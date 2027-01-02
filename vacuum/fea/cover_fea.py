"""바닥 헤드 덮개를 발로 밟는 힘 300 N (지름 40, 아래로): 아랫면 z14 고정, ABS E 2200. python3 cover_fea.py"""
import sys,os,json,numpy as np; sys.path.insert(0,'/mnt/project-files/vacuum/cad')
import build_cad as b, cadquery as cq, gmsh
D=os.path.expanduser('~/w/v/fea_cover'); os.chdir(D); s=b.headparts()['fh_cover'][0]; cq.exporters.export(s,'g.step')
gmsh.initialize(); o=gmsh.option.setNumber; o('General.Verbosity',1); gmsh.model.occ.importShapes('g.step'); gmsh.model.occ.synchronize(); ok=False
for c,mn,mx in ((14,1.0,4.),(18,.8,3.5),(10,1.2,3.)):
    o('Mesh.MeshSizeMin',mn); o('Mesh.MeshSizeMax',mx); o('Mesh.MeshSizeFromCurvature',c); o('Mesh.Algorithm3D',1); o('Mesh.ElementOrder',2); o('Mesh.SecondOrderLinear',1)
    try: gmsh.model.mesh.clear(); gmsh.model.mesh.generate(3); ok=True; break
    except Exception as e: print(e)
assert ok
nt,x,_=gmsh.model.mesh.getNodes(); X=np.zeros((int(nt.max())+1,3)); X[nt]=x.reshape(-1,3); et,_,en=gmsh.model.mesh.getElements(3); en=en[list(et).index(11)].reshape(-1,10).astype(int)[:,[0,1,2,3,4,5,6,7,9,8]]; gmsh.finalize(); u=np.unique(en); P=X[u]
fix=u[P[:,2]<14.01]; cx,cy=-58,63; near=(np.hypot(P[:,0]-cx,P[:,1]-cy)<20); top=near&(P[:,2]>P[near][:,2].max()-60)
# 윗면만: 같은 자리에서 가장 높은 절점 1 mm 안
q=[]
for i in np.where(near)[0]:
    k=near&(np.hypot(P[:,0]-P[i,0],P[:,1]-P[i,1])<1.5); q.append(P[i,2]>P[k,2].max()-.9)
ld=u[np.where(near)[0][np.array(q)]]; print('절점',len(u),'요소',len(en),'하중 절점',len(ld))
with open('m.inp','w') as f:
    f.write('*NODE,NSET=NA\n'); [f.write('%d,%.8g,%.8g,%.8g\n'%(i,*X[i])) for i in u]
    f.write('*ELEMENT,TYPE=C3D10,ELSET=EA\n'); [f.write('%d,%s\n'%(i+1,','.join(map(str,e)))) for i,e in enumerate(en)]
    f.write('*NSET,NSET=FIX\n'); [f.write('%d,\n'%i) for i in fix]; f.write('*CLOAD\n'); [f.write('%d,3,%.6g\n'%(i,-300/len(ld))) for i in ld]
