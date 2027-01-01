import cadquery as cq
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;H=(565.,90.)
L=lambda n:cq.importers.importStep(D+n+'.step').val()
m,h,b,sp,df=[L(n) for n in('drum_motor','hp_module_lower','drive_bracket','motor_swing_spring','defl_pulley_bracket')]
R=lambda s,t:s.rotate(V(H[0],0,H[1]),V(H[0],-1,H[1]),t)
for t in(4,8,10,12,14,15,16.6,19):
    q=R(m,t);print(t,'모듈',round(q.distance(h),2),end=' ')
    x=q.intersect(h)
    if x.Volume()>1: b0=x.BoundingBox();print('자리',*[round(v) for v in(b0.xmin,b0.xmax,b0.ymin,b0.ymax,b0.zmin,b0.zmax)],end='')
    y=q.intersect(b)
    if y.Volume()>1: b0=y.BoundingBox();print(' 받침판',*[round(v) for v in(b0.xmin,b0.xmax,b0.ymin,b0.ymax,b0.zmin,b0.zmax)],end='')
    print(flush=True)
for n,s in(('motor',m),('spring',sp),('defl',df)): q=s.BoundingBox();print(n,*[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
for s in sorted(m.Solids(),key=lambda s:-s.Volume())[:6]: q=s.BoundingBox();print(' 덩어리',*[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
print('받침판 ~ 스프링',sp.distance(b),' 스프링~모터 0/-9/19',[round(R(m,t).distance(sp),1) for t in(0,-9,19)])
