from sv import *
def drv(s,off,l=100,r=4):
    q=S[s];p,a=q['p'],q['ax'];c=cq.Solid.makeCylinder(r,l,V(*[p[i]-a[i]*4 for i in range(3)]),V(*[-t for t in a]))
    return hit(c,set(off)|{s},ALL)
def mv(n,off,ds):
    for d in ds:
        h=hit(L(n).translate(V(*d)),set(off)|{n},ALL,3)
        print('  ',n,d,h)
rear={'rear_panel'}|{s for s in S if s.startswith('scr_rear')}
D={n for n in J if J[n]['g']=='D'}|{s for s in S if S[s]['g']=='D'}
k={'kick_flap','kick_latch_1','kick_latch_2'}
fp={'front_panel','hinge_tap','door_gasket','gasket_ring_front','door_lock','door_lock_roof','finger_guard','band_control','ui_carrier','ui_pcb'}|D|k|{n for n in J if n.startswith(('hinge_','front_','button_','knob','drawer'))}|{s for s in S if s.startswith(('scr_front','scr_hfix','scr_tap','scr_lock','scr_ui'))}
print('히터');mv('heater_cover',fp,[(0,-4,0),(0,-30,0),(0,-100,0)]);mv('heater',fp|{'heater_cover'},[(0,-y,0) for y in(20,100,250,400,520)])
print('히터, 앞판 단 채 덮개',hit(L('heater_cover').translate(V(0,-25,0)),k|{'heater_cover'},ALL,3))
print('모터 나사',drv('scr_motor_481',rear|{'belt'}),drv('scr_motor_583',rear|{'belt'}),'벨트 단 채',drv('scr_motor_481',rear),drv('scr_motor_583',rear))
mo=rear|{'belt','scr_motor_481','scr_motor_583','motor_pulley','motor'}
mv('motor',mo,[(0,0,-10),(0,0,-25),(0,10,-25),(0,40,-25),(0,100,-25),(0,160,-25),(0,10,0),(0,40,0)]);mv('motor_pulley',mo,[(0,0,-25),(0,40,-25)])
print('풀리 나사',drv('scr_pulley',rear));pu=rear|{'belt','pulley','scr_pulley'};mv('pulley',pu,[(0,10,0),(0,40,0)])
mv('bearing_rear',pu,[(0,5,0),(0,40,0)])
print('수위');tp={'top_panel','scr_top_1','scr_top_2','scr_top_3'};print(drv('scr_press',rear),drv('scr_press',set()))
mv('pressure_sensor',rear|tp|{'scr_press'},[(0,-10,0),(0,-30,0),(0,-45,0),(0,-45,20),(0,-45,60)])
mv('pressure_sensor',tp|{'scr_press'},[(0,-45,0),(0,-45,60)])
