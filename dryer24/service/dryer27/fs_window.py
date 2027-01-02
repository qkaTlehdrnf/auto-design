from fs_acc import *
M=('fire_sense_holder','fire_sense_screw','fire_sense_foam','ntc_fire','ntc_air_out','thermal_fuse')
MV=('fire_sense_holder','fire_sense_foam','ntc_fire','ntc_air_out','thermal_fuse')
skip=M+('front_panel','kick_flap','label_copy','door_gasket','door_bowl')+tuple(n for n in J if n.startswith('door'))
import itertools
for d in((20,0,0),(20,-15,0),(20,-30,0),(20,-60,0),(20,-90,0)):
    print(d,{n:h for n in MV if (h:=hit(L(n).translate(V(*d)),skip,.5))})
w=cq.Solid.makeBox(48,62,42,V(498,0,249));print('창 48x42 길 (x498~546, z249~291, y0~62)',hit(w,skip))
bh=L('front_bulkhead');q=w.intersect(bh);b=q.BoundingBox();print('뚫을 살',round(q.Volume()),[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
S=json.load(open('screws.json'));S=S if isinstance(S,list) else list(S.values())
print('둘레 나사',[(s.get('name') or s.get('n'),s.get('p')) for s in S if isinstance(s,dict) and s.get('p') and 480<s['p'][0]<580 and 20<s['p'][1]<115 and 235<s['p'][2]<330])
print(str(S[0])[:200])
# 칸막이 묶음 빠지는 길: 모듈 기준 (-13,+30)
MO=('hp_module_upper','hp_module_lower','module_seal_gasket','hp_pallet','compressor_R290')
for d in((0,-10,0),(0,-30,0),(6,-30,0),(13,-30,0),(13,-50,0),(13,-70,0)):
    o=[]
    for n in MV:
        for m in MO:
            v=L(n).translate(V(*d)).intersect(L(m)).Volume()
            if v>.5:o.append((n,m,round(v)))
    print('묶음 길',d,o)
