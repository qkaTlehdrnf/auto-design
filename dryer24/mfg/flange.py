exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
for n in('side_panel_R','side_panel_L','door_lens','door_ring','front_panel','hinge_tap_1','hinge_tap_2','hinge_fixed','finger_guard','front_bulkhead','control_skin'):
    if n in BD: print(n,bb(L(n)))
s=L('side_panel_R')
for z in(300,456,604,713): print(z,[bb(q) for q in s.intersect(B(560,600.5,-1,30,z-1,z+1)).Solids()], '앞판',[bb(q) for q in L('front_panel').intersect(B(560,600.5,-1,30,z-1,z+1)).Solids()])
print([bb(q) for q in L('hinge_tap_1').Solids()],[bb(q) for q in L('hinge_tap_2').Solids()])
