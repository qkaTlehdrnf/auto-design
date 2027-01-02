from sv import *
fr=[n for n in J if L(n).BoundingBox().ymin<60 ]
off={n for n in J if n.startswith(('door','gasket','glass','bowl','hinge','front_','button_','knob','drawer','band','ui_','kick','finger','clamp_','latch'))}|{n for n in J if J[n]['g']=='D'}|set(S)|{'hose_gasket','hose_disp','hose_sump','heater','heater_cover','nut_hcover','top_panel','tub_gasket','door_lock','door_lock_roof'}
print('앞 부품',[n for n in fr if n not in off]);print([n for n in J if 'weight' in n or 'cw' in n or 'ballast' in n])
T=['tub_front']+[n for n in J if 'weight' in n or 'cw' in n or 'ballast' in n]
def go(g,o,ys,dz=0):
    for y in ys:
        for n in g:
            h=hit(L(n).translate(V(0,-y,dz)),o|set(g),ALL,5)
            if h:print('  ',n,y,dz,h)
print('수조 앞쪽');go(['tub_front'],off|set(T[1:]),(20,100,250,420))
o2=off|{'tub_front'}|set(T[1:])
G=[n for n in J if n.startswith(('drum_','lifter','spider','shaft')) and n!='shaft_seal']+['bearing_front']
print('드럼 묶음',G);go(G,o2|{'pulley','belt','rear_panel'},(20,200,450,700))
b=L('bearing_housing');print('앞 베어링 앞으로',hit(L('bearing_front').translate(V(0,-20,0)),o2|set(G)|{'shaft_seal'},ALL))
print('뒤 베어링을 앞에서 밀 길',hit(cq.Solid.makeCylinder(38,40,V(343,690,530),V(0,1,0)),set(G)|o2|{'bearing_rear'},ALL))
