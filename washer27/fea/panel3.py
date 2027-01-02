"""앞판 + 보강 상자 + 고정 경첩 (맞닿은 면은 붙음). 열린 문 끝 220 N + 문 무게가 경첩 눈 둘에 주는 짝힘. 쓰기: panel.py <parts 폴더> <이름> <크기>"""
import sys,numpy as np; sys.path.insert(0,'/root/w27/fea'); import fe,gmsh; _g=gmsh.model.mesh.generate
def _gg(d): gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",CV); gmsh.option.setNumber("Mesh.Algorithm3D",AL); _g(d)
gmsh.model.mesh.generate=_gg
from fe import *
CV=int(sys.argv[4]); AL=int(sys.argv[5])
import cadquery as cq
src,nm,h=sys.argv[1],sys.argv[2],float(sys.argv[3]); V=cq.Vector; L=lambda n:cq.importers.importStep(f'{src}/{n}.step').val()
W=cq.Solid.makeBox(262,80,420,V(430,-60,320)); st=[]
for n in('front_panel','hinge_tap','hinge_fixed'):
    s=L(n).intersect(W); s=max(s.Solids(),key=lambda q:q.Volume()); cq.exporters.export(cq.Workplane(obj=s),f'./{nm}_{n}.step'); st.append(f'./{nm}_{n}.step')
t,X,E,com,vol=mesh(st,h,nm); E={k:e for k,e in E.items() if vol[k]>100}; print(nm,'nodes',len(t),{k:round(v) for k,v in vol.items()},flush=True)
fx=t[(X[:,0]<430.3)|((X[:,0]>672)&(X[:,1]>5)&(X[:,1]<8))|(X[:,2]<320.3)|(X[:,2]>739.7)]
big=min(vol,key=lambda k:abs(com[k][1]+5)); rr=np.hypot(X[:,0]-597.5,X[:,1]+22); ax=(rr<7.2)
up,lo=t[ax&(X[:,2]>530)],t[ax&(X[:,2]<530)]; print('고정 점',len(fx),'눈 점',len(up),len(lo),X[ax].min(0).round(1),X[ax].max(0).round(1))
with open(nm+'.inp','w') as f:
    head(f,t,X,E); f.write('*MATERIAL,NAME=S\n*ELASTIC\n206000,.3\n'); [f.write(f'*SOLID SECTION,ELSET=E{k},MATERIAL=S\n') for k in E]
    f.write('*BOUNDARY\n'); [f.write(f'{n},1,3\n') for n in fx]
    for d in(1,2):
        f.write('*STEP\n*STATIC\n*CLOAD,OP=NEW\n'); 
        for g,s in((up,-1),(lo,1)): [f.write(f'{n},{d},{s*547/len(g):.6g}\n{n},3,{-127/len(g):.6g}\n') for n in g]
        f.write('*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')
print(solve(nm,2)); R=frd(nm); ix=np.full(int(t.max())+1,-1); ix[t]=np.arange(len(t))
U=[r for r in R if r[0].startswith('DISP')]; S=[r for r in R if r[0].startswith('STRESS')]
for c,(u,s) in enumerate(zip(U,S)):
    w=np.zeros((len(t),3)); w[ix[u[1]]]=u[2][:,:3]; v=np.zeros(len(t)); v[ix[s[1]]]=vm(s[2]); a=w[ix[up]].mean(0); b=w[ix[lo]].mean(0); k=c
    print('닫힌 쪽 힘 x' if c==0 else '90도 힘 y','눈 위',a.round(3),'아래',b.round(3),'문 끝 처짐 mm',round(abs(a[k]-b[k])/151*524,2))
    for e,n in zip(E,('앞판','상자','고정')):
        q=ix[np.unique(E[e][1].astype(int))]; o=q[np.argsort(-v[q])]; print('   ',round(vol[e]),[round(v[o[i]]) for i in(0,10,50,200) if i<len(o)],X[o[0]].round(0))
