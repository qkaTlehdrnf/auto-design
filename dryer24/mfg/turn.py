# 180도 돌림 (x -> 600-x, z -> 1060-z) 뒤 앞판 구멍과 뒤 부품에 닿는지
exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
MV=[n for n in('hinge_fixed','hinge_barrel_1','hinge_barrel_2','finger_guard','door_seal_soft','blank_cover','door_catch','door_switch','door_hall','latch_plug','sensor_plug','hinge_pin','hinge_door','pin_plug_1','pin_plug_2','hinge_bush_1','hinge_bush_2','door_lens','door_ring','door_bowl','door_trim','door_gasket','latch_hook','door_magnet') if n in BD]
R={n:L(n).rotate(V(300,0,530),V(300,1,530),180) for n in MV}
for n in MV: print(n,[(a,v) for a,v in hit(R[n],tuple(MV)) if v>.3],'| 지금',[(a,v) for a,v in hit(L(n),tuple(MV)) if v>.3])
