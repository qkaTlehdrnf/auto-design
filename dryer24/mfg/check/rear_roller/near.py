import cadquery as cq,glob,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
Q={'오른 선반':(558,596,519,583,345,362),'왼 선반':(4,42,519,583,345,362),'오른 옆살':(545,582,519,583,325,350),'왼 옆살':(18,55,519,583,325,350),'오른 발':(540,582,578,584.6,310,350),'왼 발':(18,60,578,584.6,310,350)}
P={}
for f in glob.glob(D+'*.step'):
    n=os.path.basename(f)[:-5]
    try: s=cq.importers.importStep(f).val();P[n]=(s,s.BoundingBox())
    except Exception: pass
for k,(a,b,c,d,e,f) in Q.items():
    t=cq.Solid.makeBox(b-a,d-c,f-e,V(a,c,e));r=[]
    for n,(s,q) in P.items():
        if q.xmin>b+4 or q.xmax<a-4 or q.ymin>d+4 or q.ymax<c-4 or q.zmin>f+4 or q.zmax<e-4: continue
        x=t.distance(s)
        if x<4: r.append((n,round(x,1)))
    print(k,r)
# 축 볼트: 뒤 뺨 뒤로 빼는 길
t=cq.Solid.makeCylinder(4,40,V(537.2,556,356),V(0,1,0))
W=cq.importers.importStep('/mnt/project-files/dryer24/hp10/branch_roller/parts/rear_bulkhead.step').val();K=cq.importers.importStep('/mnt/project-files/dryer24/hp10/branch_roller/parts/rear_roller_bracket_R.step').val()
print('축 뒤로 빼기 길에 걸림: 뒤벽',round(t.intersect(W).Volume()),'받침',round(t.intersect(K).Volume()))
t=cq.Solid.makeCylinder(8,120,V(537.2,397,356),V(0,1,0));r=[]
for n,(s,q) in P.items():
    if n.startswith('drum') or q.xmin>546 or q.xmax<529 or q.ymax<397 or q.ymin>517 or q.zmin>365 or q.zmax<347: continue
    if t.distance(s)<1: r.append(n)
print('앞쪽 공구 길 걸림 (드럼 뺀 뒤)',r)
# 열째 판
for a,b in(('capillary_clip_corner','hp_module_upper'),('motor_swing_wire_guard','motor_swing_spring')):
    if a in P: q=P[a][1];print(a,[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)],b,round(P[a][0].distance(P[b][0]),2))
print([n for n in P if 'corner' in n or 'clip' in n][:30])
u,q=P['hp_module_upper']
for y in(545,548,551,554,557,560):
    c=u.intersect(cq.Solid.makeBox(60,.5,30,V(415,y,230)));
    if c.Volume()>0.1: bb=c.BoundingBox();print('윗하우징 y',y,[round(v,1) for v in(bb.xmin,bb.xmax,bb.zmin,bb.zmax)],round(c.Volume()/.5,1))
