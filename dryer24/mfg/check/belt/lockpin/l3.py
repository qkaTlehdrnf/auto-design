src=open('lock.py').read().split("mov=[")[0];exec(src)
import math
mov=['drum_motor','motor_swing_plate','drum_motor_pulley','motor_earth_bracket','motor_earth_spring']
a=-14.5
rot=lambda s,a:s.rotate(V(H[0],0,H[1]),V(H[0],1,H[1]),-a)
for f in ('scr_drv_550','scr_motor_earth'):
    pass
res=[]
for x in range(566,588,3):
    for z in range(50,126,5):
        r=math.hypot(x-575,z-140)
        if r<24: continue
        w=cyl(x,z,5,515,518.2)
        if P.intersect(w).Volume()<.7*w.Volume(): continue
        if C.distance(w)<0: continue
        back={};bk=cyl(x,z,3.6,519,645)
        h=[(k,round(s.BoundingBox().ymin)) for k,s in O.items() if k not in('drum_motor_cradle','motor_swing_post','rear_panel') and bk.distance(rot(s,a) if k in mov else s)<.5]
        pw=P.distance(cyl(x,z,3.6,519,586));
        hp=P.intersect(cyl(x,z,1,587,592)).Volume()>1
        fr=cyl(x,z,6,488,511.5);hf=[k for k,s in O.items() if k not in('drum_motor_cradle',) and fr.distance(rot(s,a) if k in mov else s)<.3]
        # 귀 (고리 판에서 자람) 가 도는 동안 걸리는 것
        t0=rot(cyl(x,z,8,512,515),-a)   # 0도 자리
        sw=set()
        for b in(-14.5,-7,0,7,14.5):
            t=rot(t0,b)
            for k,s in O.items():
                if k in('drum_motor_cradle',)+tuple(mov): continue
                if t.distance(s)<(.3 if k=='motor_swing_post' else 1.5) : sw.add(k)
            if b==0:
                for k in mov[:1]:
                    if t.distance(O[k])<1: sw.add('*'+k)
        res.append((x,z,round(r),'뒤',h,'기둥 안 빔',round(pw,1),'뒤벽 있음',hp,'앞',hf,'귀',sorted(sw)))
for q in res: print(q)
