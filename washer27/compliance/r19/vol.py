# 미국 용량 다시 셈: 축 (343, z530) 둘레로 반지름 방향 첫 면까지. 문 유리가 차지한 몫을 뺌
import cadquery as cq,trimesh,numpy as np
def T(n):
  s=cq.Compound.makeCompound(cq.importers.importStep('cad/parts/'+n+'.step').vals()); o='/tmp/w/r19/v_'+n+'.stl'; cq.exporters.export(cq.Workplane(obj=s),o,tolerance=.1,angularTolerance=.1); return trimesh.load(o,force='mesh')
W=trimesh.util.concatenate([T(n) for n in('drum_shell','drum_front','drum_back','lifter_1','lifter_2','lifter_3','door_gasket')]); B=T('door_bowl')
ys=np.arange(1,640,3.); th=np.radians(np.arange(0,360,3.)); R=np.full((len(ys),len(th)),0.);I=R.copy()
O=np.array([(343,y,530) for y in ys for _ in th],float); D=np.array([(np.cos(a),0,np.sin(a)) for _ in ys for a in th])
for M,A,f in((W,R,'min'),(B,I,'max')):
  loc,ir,_=M.ray.intersects_location(O,D,multiple_hits=True); r=np.hypot(loc[:,0]-343,loc[:,2]-530)
  for q,x in zip(ir,r):
    i,j=divmod(q,len(th)); 
    if f=='min': A[i,j]=x if A[i,j]==0 else min(A[i,j],x)
    else: A[i,j]=max(A[i,j],x)
V=np.where(R>0,np.maximum(R**2-np.minimum(I,R)**2,0)/2,0)*np.radians(3)*3
p=V.sum(1)/1e6
for y0 in(13,20,30,40,60,80,100): print('앞 끝 y',y0,'부터',round(p[ys>=y0].sum()/28.3168,2),'cu ft')
for k in range(0,40,2): print(ys[k],'벽 반지름 가운데값',round(np.median(R[k])),'유리',round(np.median(I[k])))
# 문과 고무가 닿는 자리
g=T('door_gasket'); print('고무 앞쪽',g.bounds)
Wn=trimesh.util.concatenate([T(n) for n in('drum_shell','drum_front','drum_back')]); Q=R*0
loc,ir,_=Wn.ray.intersects_location(O,D,multiple_hits=True); r=np.hypot(loc[:,0]-343,loc[:,2]-530)
for q,x in zip(ir,r):
  i,j=divmod(q,len(th)); Q[i,j]=x if Q[i,j]==0 else min(Q[i,j],x)
m=ys>=92; A=lambda Z:(Z[m]**2/2).sum()*np.radians(3)*3/1e6/28.3168
print('드럼만 (살 없이)',round(A(Q),3),'살 바깥 꼴을 뺀 값',round(A(R),3),'살 셋이 차지',round(A(Q)-A(R),3))
L=cq.importers.importStep('cad/parts/lifter_1.step'); print('살 하나 재료 부피 L',sum(s.Volume() for s in L.vals())/1e6)
i=np.argmin(abs(ys-370)); print('y370 반지름',[int(x) for x in R[i][20:41]])
B2=T('drum_back'); rr=np.arange(5,286,5.); O2=np.array([(343+r*np.cos(a),300.,530+r*np.sin(a)) for r in rr for a in th]); loc,ir,_=B2.ray.intersects_location(O2,np.tile([0,1.,0],(len(O2),1)),multiple_hits=False)
Y=np.full(len(O2),640.);Y[ir]=loc[:,1];Y=Y.reshape(len(rr),len(th)); print('뒤판 앞면 y',[(int(r),round(np.median(Y[k]))) for k,r in enumerate(rr) if k%5==0])
back=((Y-300)*rr[:,None]).sum()*5*np.radians(3)/1e6/28.3168; f=(ys>=92)&(ys<300); fr=(Q[f]**2/2).sum()*np.radians(3)*3/1e6/28.3168; print('드럼 (뒤판 꼴대로)',round(fr+back,3))
fz=(ys>=13)&(ys<92); print('드럼 앞~고무, 유리 뺀 몫',round(V[fz].sum()/1e6/28.3168,3),'+ 고무와 드럼 사이 틈',round(np.pi*.215**2*.012*35.31,3))
