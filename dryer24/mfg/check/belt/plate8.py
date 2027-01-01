"""여덟째 판 (13:48 STEP): 혀·기둥·다리·통·막이·모세관 재기"""
import cadquery as cq,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
for f in sorted(os.listdir(D)):
    if not f.endswith('.step'): continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>400 and q.zmin<330 and q.ymax>180: S[f[:-5]]=(s,q)
bb=lambda s:[round(v,1) for v in(s.xmin,s.xmax,s.ymin,s.ymax,s.zmin,s.zmax)]
def near(b,skip=(),lim=9,k=8):
    B=b.BoundingBox();o=[]
    for n,(s,q) in S.items():
        if n in skip or q.xmin>B.xmax+lim or q.xmax<B.xmin-lim or q.ymin>B.ymax+lim or q.ymax<B.ymin-lim or q.zmin>B.zmax+lim or q.zmax<B.zmin-lim: continue
        d=b.distance(s)
        if d<lim: o.append((round(d,1),n))
    return sorted(o)[:k]
def sec(n,pl,at,w=.3,cy=555):
    b={'z':(900,900,w),'y':(900,w,900),'x':(w,900,900)}[pl];c=(at if pl=='x' else 300,at if pl=='y' else 300,at if pl=='z' else 300)
    return [bb(a.BoundingBox()) for a in S[n][0].intersect(cq.Workplane('XY').box(*b).translate(c).val()).Solids()]
if __name__=='__main__':
    for n in('motor_swing_stop_ring','motor_swing_post','motor_post_link','motor_swing_spring','motor_swing_spring_legs','motor_swing_washer','motor_swing_pin_rear','motor_swing_wire_guard','motor_swing_plate','aux_fan_shroud','aux_fan_duct_box','aux_fan_120','drive_bracket'): print(n,bb(S[n][1]),[bb(a.BoundingBox()) for a in S[n][0].Solids()] if len(S[n][0].Solids())>1 else '',near(S[n][0],(n,)) if n not in('drive_bracket',) else '')
    for x in(512,520,528,532.5,540,552): print('고리 x',x,sec('motor_swing_stop_ring','x',x))
    for y in(519,521,525,530): print('고리 y',y,sec('motor_swing_stop_ring','y',y))
    for z in(23,30,60,85,97,101,106,112,125,140,150): print('기둥 z',z,sec('motor_swing_post','z',z))
    for z in(50,100,150): print('상자 z',z,sec('aux_fan_duct_box','z',z),'앞판',sec('aux_fan_shroud','z',z))
