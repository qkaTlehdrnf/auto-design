from sv import *
k={'kick_flap','kick_latch_1','kick_latch_2','kick_shield','scr_shield_1','scr_shield_2'}
K=L('kick_shield');N=['base_pan','pump','side_panel_L','side_panel_R','front_panel','front_strip','scr_front_bL','scr_front_bR','hose_sump']
def grid(skip):
    free=set()
    for y in range(0,-45,-3):
        for z in range(0,31,3):
            h=hit(K.translate(V(0,y,z)),k|skip,N,th=5)
            if not h:free.add((y,z))
    seen={(0,0)};q=[(0,0)]
    while q:
        y,z=q.pop()
        for a in(-3,0,3):
            for b in(-3,0,3):
                n=(y+a,z+b)
                if n in free and n not in seen:seen.add(n);q.append(n)
    return free,seen
for sk in(set(),{'front_panel','scr_front_bL','scr_front_bR'},{'pump'}):
    f,s=grid(sk);print('뺀 것',sk,'닿는 가장 앞',min(y for y,z in s),'빈 칸',len(f),sorted(s)[:6])
for d in((0,-3,0),(0,-6,0),(0,-9,0),(0,-6,12),(0,-12,15),(0,-20,18)):
    t=K.translate(V(*d))
    for n in N[:6]:
        q=t.intersect(L(n));
        if q.Volume()>1:
            b=q.BoundingBox();print(d,n,round(q.Volume()),[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
# 펌프 뒤 나사 3: 앞판 뗀 채/단 채
fp={'front_panel','hinge_tap','door_gasket','gasket_ring_front','door_lock','door_lock_roof'}|{n for n in J if n.startswith('hinge_') or J[n]['g']=='D'}|{s for s in S if s.startswith(('scr_front','scr_hfix','scr_tap','scr_lock')) or S[s]['g']=='D'}|{'finger_guard','guard_sleeve_x2'}
for s in('scr_pump_1','scr_pump_2','scr_pump_3'):
  x,y,z=S[s]['p']
  for top in(115,130,150):
    t=cq.Solid.makeCylinder(16,40,V(x,y,top),V(0,0,1));a=cq.Solid.makeBox(50,y+80,40,V(x-25,-80,top))
    print(s,'머리 z',top,'앞판 단 채',hit(a,k|{s},ALL),'뗀 채',hit(t,k|fp|{s},ALL),hit(a,k|fp|{s},ALL))
