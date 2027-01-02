# 덮개를 연 채 (kick_flap 빼고), 막이 판이 붙은 채: 앞 (y=-5) 에서 곧은 손가락 Ø5.6/Ø12 이 얼마나 깊이 들어가고 무엇에 닿나
import cadquery as cq,glob,os,trimesh,numpy as np,sys
M={}
for f in glob.glob('cad/parts/*.step'):
  n=os.path.basename(f)[:-5]
  s=cq.Compound.makeCompound(cq.importers.importStep(f).vals()); b=s.BoundingBox()
  if n=='kick_flap' or b.zmin>262 or b.ymin>260: continue
  o='/tmp/w/r19/k_'+n+'.stl'; cq.exporters.export(cq.Workplane(obj=s),o,tolerance=.1,angularTolerance=.2); M[n]=trimesh.load(o,force='mesh')
names=list(M); A=trimesh.util.concatenate([M[n] for n in names]); own=np.concatenate([[i]*len(M[n].faces) for i,n in enumerate(names)])
xs=np.arange(4,684,2.);zs=np.arange(20,262,2.); G=np.array([(x,-30.,z) for x in xs for z in zs]); D=np.tile([0,1.,0],(len(G),1))
loc,ir,it=A.ray.intersects_location(G,D,multiple_hits=False)
dep=np.full(len(G),300.);who=np.full(len(G),-1); dep[ir]=loc[:,1];who[ir]=own[it]
H=dep.reshape(len(xs),len(zs));W=who.reshape(H.shape)
for d in(5.6,12.):
  k=int(np.ceil(d/2/2)); off=[(i,j) for i in range(-k,k+1) for j in range(-k,k+1) if np.hypot(i,j)*2<=d/2]
  R=np.full(H.shape,999.);Q=np.zeros(H.shape,int)-1
  for i,j in off:
    S=np.roll(np.roll(H,-i,0),-j,1);T=np.roll(np.roll(W,-i,0),-j,1);m=S<R;R=np.where(m,S,R);Q=np.where(m,T,Q)
  R=R[3:-3,3:-3];Q=Q[3:-3,3:-3];print('지름',d)
  deep=R>32
  for q in np.unique(Q[deep]):
    m=deep&(Q==q);I=np.argwhere(m);print('  깊이>32:',names[q] if q>=0 else '닿는 것 없음',m.sum(),'x',xs[I[:,0].min()+3],xs[I[:,0].max()+3],'z',zs[I[:,1].min()+3],zs[I[:,1].max()+3],'y최소',round(R[m].min(),1))
