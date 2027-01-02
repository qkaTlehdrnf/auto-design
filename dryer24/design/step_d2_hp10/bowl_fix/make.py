# 문 안쪽 사발 고정과 막음, 둘째 판 (디자인, 2027-01-01): 경첩 쪽 벽을 앞뒤로 곧게 (빼기 각 1도). python make2.py 24|27 <out>
import cadquery as cq,math,sys,json,os
K,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); A='/mnt/project-files/'; k24=K=='24'
if k24: P=P2=A+'dryer24/hp10/out/parts/'; CX=300.
else: P=A+'dryer27/cad/door540/'; P2=A+'dryer27/cad/parts/'; CX=343.
CZ=530.;PY=-22.;W=cq.Workplane
L=lambda n:cq.importers.importStep((P if os.path.exists(P+n+'.step') else P2)+n+'.step').val()
b=L('hinge_pin').BoundingBox();PX=(b.xmin+b.xmax)/2
lathe=lambda p:W("XY",origin=(CX,0,CZ)).polyline(p).close().revolve(360,(0,0,0),(0,1,0))
ann=lambda a,b,y0,y1:lathe([(a,y0),(b,y0),(b,y1),(a,y1)])
cyl=lambda r,y0,y1,x,z:W("XZ",origin=(x,y0,z)).circle(r).extrude(-(y1-y0))
def box(x0,x1,y0,y1,z0,z1): return W().add(cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0)))
RV,T,t1=54.,2.2,math.tan(math.radians(1))
ro,sh,rw,fl,RS=(176.5,191.,196.,207.,209.5) if k24 else (198.7,215.,220.5,232.8,235.5)
XP=PX-RV-.1                       # 벽 바깥면 (앞 끝 y-27.5 에서): 경첩 비움 원기둥에 닿는 평면
ANG=[60,105,150,-150,-105,-60]; YF,YB,YS=-27.5,-25.9,-25.6      # 혀 앞·뒤, 고리 턱 앞면
B0,R0=W().add(L('door_bowl')),W().add(L('door_ring'))
hz=W("XY",origin=(PX,PY,CZ-176)).circle(RV).extrude(352)
half=lambda x0:W("XY",origin=(0,0,CZ-130)).polyline([(CX+100,YF-2),(x0+2*t1,YF-2),(x0-(-2-YF)*t1,-2),(CX+100,-2)]).close().extrude(260)   # 뒤로 갈수록 안으로 1도
cone=lambda r:lathe([(0,YF-2),(r+2*t1,YF-2),(r-(-2-YF)*t1,-2),(0,-2)])
big=lambda r:lathe([(0,-40),(r,-40),(r,0),(0,0)])
U=cone(ro+T).union(half(XP).intersect(big(rw-.3))); V=cone(ro).union(half(XP-T).intersect(big(rw+3)))
zr=math.sqrt(rw**2-(XP-CX)**2); print('축',PX,'벽 x',XP,'벽 끝 z ±',round(zr,1))
sec=box(CX+ro*.8,CX+260,-40,0,CZ-zr-.5,CZ+zr+.5)
# 사발: 구멍 메움, 테두리를 벽 안쪽까지만, 벽 + 혀
B=B0.union(ann(ro-1.2,fl-.4,-8,-5).cut(hz)); B=B.cut(sec.cut(U).cut(big(ro-1)).intersect(box(0,800,-12,0,0,900)))
wall=U.cut(V).intersect(box(CX+50,CX+260,YF,-5,CZ-zr-1,CZ+zr+1)).intersect(sec)
fill=U.intersect(ann(ro-1.2,rw,-8,-5)).intersect(sec)
tong=ann(ro,sh+2.6,YF,YB).intersect(sec).cut(V).intersect(box(XP-6,900,-40,0,0,900).union(cone(ro+T+.5)))
hd=L('hinge_door')
for dx,dz in((0,0),(-.6,0),(-.3,0),(-.5,.5),(-.5,-.5),(0,.6),(0,-.6)): tong=tong.cut(W().add(hd.translate(cq.Vector(dx,0,dz))))
B=B.union(fill).union(wall).union(tong)
R=R0
if not k24:      # 27인치 고리는 경첩 둘레를 24인치보다 8 mm 더 비웠음 → 24인치와 같은 x 까지 되살리고 그 자리에 곧은 벽
    prof=lathe([(220.5,-27.6),(223.3,-27.6),(223.3,-10.5),(233.4,-10.5),(248.6,-18),(248.6,-24.6),(251,-24.6),(251,-19.6),(234.6,-8),(220.5,-8)])
    solid=lathe([(220.5,-24.6),(250,-24.6),(250,-19),(234.4,-8),(220.5,-8)])
    X0=PX-65
    R=R.cut(ann(213,246,-27.8,-23.6).intersect(box(X0,XP,-40,0,CZ-176,CZ+176)).intersect(W("XY",origin=(PX,PY,CZ-176)).circle(62.2).extrude(352)))
    R=R.union(prof.intersect(box(X0,XP,-40,0,CZ-176,CZ+176))).union(solid.intersect(box(XP-2.5,XP,-40,0,CZ-176,CZ+176)))
    for n in('hinge_door','glass_foam','door_seal_soft'): R=R.cut(W().add(L(n)))
S=[(CX+RS*math.cos(math.radians(a)),CZ+RS*math.sin(math.radians(a))) for a in ANG]
fp=[(207,-16),(217.2,-16),(217.2,-15.3),(208.5,-9.5),(207,-9.5)] if k24 else [(233,-15),(242.2,-15),(242.2,-13.9),(234.5,-9.5),(233,-9.5)]
for a,(x,z) in zip(ANG,S):
    B=B.union(cyl(4.2,-8,-5,x,z)); R=R.union(cyl(3.75,-20.5,-8,x,z))
    R=R.union(lathe(fp).intersect(box(CX,CX+300,-30,0,CZ-3.75,CZ+3.75).rotate((CX,0,CZ),(CX,1,CZ),-a)))
for x,z in S: B=B.cut(cyl(1.7,-9,-4,x,z)); R=R.cut(cyl(1.2,-19,-7,x,z))
R=R.cut(ann(sh-1,sh+2.9,-30,YS).intersect(box(XP,900,-40,0,CZ-120,CZ+120)))
R=R.cut(box(XP+.1,900,-23.7,0,CZ-zr-25,CZ+zr+25).intersect(ann(rw-1,fl+4,-23.7,0)))      # 고리 벽도 같은 곧은 평면에서 끝남 (받침 턱과 앞뒤로 겹치던 자리)
def one(w,n):
    w=w.clean(); s=sorted(w.solids().vals(),key=lambda q:-q.Volume()); print(n,'덩어리',[round(q.Volume(),1) for q in s][:4],'valid',s[0].isValid()); return s[0]
B,R=one(B,'사발'),one(R,'고리')
for n,w in(('door_bowl',B),('door_ring',R)): cq.exporters.export(W().add(w),f'{O}/{n}.step')
sc=[cyl(2.75,-5,-3.1,x,z).union(cyl(1.45,-14.5,-5,x,z)).val() for x,z in S]
cq.exporters.export(W().add(cq.Compound.makeCompound(sc)),f'{O}/scr_bowl_st29x95_x6.step')
out={'volume_cm3':{'bowl':[round(B0.val().Volume()/1e3,2),round(B.Volume()/1e3,2)],'ring':[round(R0.val().Volume()/1e3,2),round(R.Volume()/1e3,2)]},'screws':[[round(x,1),round(z,1)] for x,z in S]}
ov={'bowl-ring':round(B.intersect(R).Volume(),2)}; miss=[]
for n in ['door_lens','door_trim','glass_foam','door_gasket','hinge_door','latch_hook','door_magnet','door_seal_soft','hinge_fixed','hinge_barrel_1','hinge_barrel_2','finger_guard','blank_cover','hinge_pin','front_panel']:
    try:q=L(n)
    except Exception: miss.append(n);continue
    v=[round(w.intersect(q).Volume(),2) for w in(B,R)]
    if any(v): ov[n]=v+[round(w.val().intersect(q).Volume(),2) for w in(B0,R0)]
out['overlap_mm3 (0 이 아닌 것만)']=ov;out['없어서 안 본 부품']=miss
nb=B.cut(B0.val());nr=R.cut(R0.val());sw={};print('겹침 끝',flush=True)
fix={n:L(n) for n in('hinge_fixed','finger_guard','blank_cover','front_panel') if n not in miss}
for a in(.5,1,2,4,8,20,45,75,105):
    for s in(1,-1): sw[f'{s*a}']=round(sum(m.rotate(cq.Vector(PX,PY,0),cq.Vector(PX,PY,1),s*a).intersect(q).Volume() for m in(nb,nr) for q in fix.values()),1)
out['열림 각 (+/-) 에서 새 살과 고정 부품 겹침']=sw
import numpy as np
def mesh(s):
    v,f=s.tessellate(.02,.05); v=np.array([(p.x,p.y,p.z) for p in v]); return v[np.array(f)]
MB,MR,MH=mesh(B),mesh(R),mesh(hd)
def seg(M,x,z):      # y 방향 광선이 지나는 살의 구간
    a,b,c=M[:,0],M[:,1],M[:,2]; d=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2])
    with np.errstate(all='ignore'):
        u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/d; w=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/d
        k=(abs(d)>1e-9)&(u>=0)&(w>=0)&(u+w<=1)
    y=np.sort(u[k]*a[k,1]+w[k]*b[k,1]+(1-u[k]-w[k])*c[k,1]); y=[q for i,q in enumerate(y) if i==0 or q-y[i-1]>1e-4]
    return [(round(float(y[i]),2),round(float(y[i+1]),2)) for i in range(0,len(y)-1,2)]
und={'사발':[],'고리':[]};op=[]
for a10 in range(0,400,10):
    a=a10/10; d=math.cos(math.radians(a)),math.sin(math.radians(a))
    for r2 in range(int(2*ro)-6,int(2*fl)+8,2):
        r=r2/2+.13; x,z=CX+r*d[0],CZ+r*d[1]; sb=seg(MB,x,z); sr=seg(MR,x,z)
        if len(sb)>1: und['사발'].append((a,r,sb))
        if len(sr)>1: und['고리'].append((a,r,sr))
        if r<sh+2 and not sb and not sr and not seg(MH,x,z): op.append((a,r))
out['앞뒤로 겹친 자리 수']={k:len(v) for k,v in und.items()};out['뚫린 자리 (각, 반지름)']=op
print({k:v[:6] for k,v in und.items()})
json.dump(out,open(f'{O}/check.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False))
