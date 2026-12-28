import cadquery as cq,glob
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={n[:-5]:L(n) for n in glob.glob('*.step')}
P='/mnt/project-files/dryer24/hp10/out/parts/'
for n in('side_panel_L','side_panel_R','base_pan','front_bulkhead','ebox','hp_module_lower','hp_module_upper','plinth_filter_cassette','harness_drive','drum_front_ring','lint_housing','tank_housing'): S['hp:'+n]=L(P+n+'.step')
mv=lambda s,v,t:s.moved(cq.Location(cq.Vector(*[q*t for q in v])))
G=['front_panel','control_skin','band_control','key_mat','ui_carrier_fr','controller_pcb','hinge_tap_1','hinge_tap_2','knob_seat']
O=[n for n in S if n.startswith('hp:')]+['top_panel']
for nm,v,ts in(('앞판 묶음을 앞에서 끼움',(0,-1,0),(0,.5,2,5,10,20,40,80)),('앞판 묶음 8 mm 들기',(0,0,1),(2,4,8))):
    r={}
    for t in ts:
        for a in G:
            m=mv(S[a],v,t)
            for o in O:
                x=m.intersect(S[o]).Volume()
                if x>.3: r.setdefault((a,o),[]).append((t,round(x,1)))
    print(nm); [print('  ',k,w) for k,w in r.items()]
# 두 옆 모서리: 바탕 0 위치에서 옆판 앞 모서리와 맞물림, 포켓 벽과 상대 부품 틈
F=S['front_panel']
for n in('blank_cover','finger_guard','hinge_fixed','hinge_tap_1','hinge_tap_2','door_seal_soft','door_trim'): print(n,'앞판까지 거리',round(S[n].distance(F),2))
