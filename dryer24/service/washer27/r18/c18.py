from sv import *
k={'kick_flap','kick_latch_1','kick_latch_2','kick_shield','scr_shield_1','scr_shield_2'}
K=L('kick_shield');B=K.BoundingBox();print('막이',[round(v,1) for v in(B.xmin,B.xmax,B.ymin,B.ymax,B.zmin,B.zmax)])
fb=L('front_panel').BoundingBox();print('앞판 아래',fb.zmin,'띠',[round(getattr(L('front_strip').BoundingBox(),a),1) for a in('ymin','ymax','zmin','zmax')])
import itertools
for d in((0,0,3),(0,0,6),(0,-3,3),(0,-6,3),(0,-6,6),(0,-10,6),(0,-12,10),(0,-20,10),(0,-20,20),(0,-40,20),(-10,-5,3),(-20,-6,6)):print('막이',d,hit(K.translate(V(*d)),k,ALL))
def box(x,X,y,Y,z,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,V(x,y,z))
for s in('scr_pump_1','scr_pump_2','scr_pump_3'):
    x,y,z=S[s]['p'];z0=z+3
    for r in(3,3.5):print(s,'축',r,hit(cq.Solid.makeCylinder(r,60,V(x,y,z0),V(0,0,1)),k|{s},ALL))
    for h in(25,35,45,55,65,75):
        # 짧은 래칫: 머리 Ø28 높이 20, 팔 폭 16 앞으로
        t=cq.Solid.makeCylinder(14,20,V(x,y,z0+h),V(0,0,1));a=box(x-8,x+8,-60,y,z0+h+3,z0+h+15)
        print(' ',s,'래칫 높이',h,hit(t,k|{s},ALL),hit(a,k|{s},ALL))
    for H in(60,80,100):print('  손 (폭 80)',H,hit(box(x-40,x+40,y-30,y+30,z0+30,z0+30+H),k|{s},ALL))
for n in('hose_sump','hose_drain','hose_emergency'):
    b=L(n).BoundingBox();print(n,[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
v=L('inlet_valves');top={'top_panel','inlet_valves','hose_inlet','scr_valve_1','scr_valve_2'};b=v.BoundingBox();print('밸브',[round(c) for c in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for y in(-20,-25,-35,-45,-55,-70):
    print(y,{z:h for z in(0,10,20,40,70,110) if (h:=hit(v.translate(V(0,y,z)),top,ALL))})
