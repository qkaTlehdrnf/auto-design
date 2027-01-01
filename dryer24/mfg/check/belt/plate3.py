"""셋째 판 STEP: 흔들 판이 −9~+19도에서 받침판 슬롯과 둘레에 닿는가"""
import cadquery as cq,os,math
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;H=(565.,90.)
L=lambda n:cq.importers.importStep(D+n+'.step').val()
mv=['motor_swing_plate','drum_motor','drum_motor_pulley','drum_motor_cradle']+[f'motor_swing_collar_{i}' for i in(1,2,3,4)]
M={n:L(n) for n in mv if os.path.exists(D+n+'.step')};print('도는 것',list(M))
skip=('belt','swing_spring','swing_damper','pin_motor','swing_pin','collar','swing_plate','drum_motor')
S={}
for f in sorted(os.listdir(D)):
    n=f[:-5]
    if not f.endswith('.step') or any(k in n for k in skip): continue
    try: s=L(n);b=s.BoundingBox()
    except Exception: continue
    if b.xmin<630 and b.xmax>430 and b.ymin<540 and b.ymax>340 and b.zmin<230 and b.zmax>20: S[n]=s
print('둘레',list(S))
for t in(-9,-7,-6,0,16.6,17,19):
    for n,s in M.items():
        q=s.rotate(V(H[0],0,H[1]),V(H[0],-1,H[1]),t)
        r=sorted((round(q.distance(o),1),k) for k,o in S.items())
        r=[x for x in r if x[0]<6 and not(n!='motor_swing_collar' and x[1] in('motor_swing_post',))][:4]
        o=[(k,round(q.intersect(S[k]).Volume())) for d,k in r if d==0]
        if r: print(t,n,r,'겹침 mm3',o,flush=True)
