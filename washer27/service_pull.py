"""소비자 부품 빼기: 윗판·서랍을 뺀 뒤 세제함 통을 위로 100 mm, 문 잠금을 뒤로/문 구멍 쪽으로. 걸리는 부품과 부피 (문턱 1 mm3)"""
import json,cadquery as cq; V=cq.Vector
J=json.load(open('cad/parts.json')); SC={s['name']:s for s in json.load(open('cad/screws.json'))}; L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val(); C={}
def run(m,path,skip):
    s=L(m); o={}
    for d in path:
        t=s.translate(V(*d)); A=t.BoundingBox()
        for n in list(J)+list(SC):
            if n==m or n in skip or (n in SC and (m in str(SC[n]) )): continue
            q=C.setdefault(n,L(n)); B=q.BoundingBox()
            if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
            r=t.intersect(q); v=r.Volume() if r and r.Solids() else 0
            if v>1: o.setdefault(n,[]).append((d,round(v)))
    print(m,'걸림 없음' if not o else {k:(len(v),v[0],max(v,key=lambda x:x[1])) for k,v in o.items()})
up=[(5,0,0),(9,0,0)]+[(9,0,z) for z in(3,10,20,35,50,70,85,100,115)]
run('dispenser_box',up,{'top_panel','drawer','drawer_front','dispenser_lid','hose_inlet','hose_disp','rail_front_end','scr_rail_end_1','scr_rail_end_2','scr_rail_top_L','scr_disp','scr_disp_r','scr_top_1','scr_top_2','scr_top_3'})
run('door_lock',[(0,y,0) for y in(5,15,30)]+[(x,30,0) for x in(20,60,120)],{'door_hook','door_gasket','gasket_ring_front','door_lock_roof','scr_lock_1','scr_lock_2'})

# 앞판 묶음 (보강 상자·고정 경첩·막이·문 잠금) 을 10 올렸다가 앞으로: 조작 띠·받침·윗판·아래 덮개·고무 고리·나사를 뺀 뒤
G={'front_panel','hinge_tap'}; OFF={'band_control','ui_carrier','ui_pcb','knob','knob_seat','drawer','drawer_front','top_panel','kick_flap','kick_latch_1','kick_latch_2','door_gasket','gasket_ring_front','hinge_fixed','finger_guard','guard_sleeve_x2','door_lock','door_lock_roof','earth_nut','hinge_tap','front_panel','door_hook'}|{n for n in SC if n.startswith(('scr_front','scr_hfix','scr_tap','scr_lock','scr_earth','scr_ui','scr_top'))}|{n for n in J if n.startswith(('button_','hinge_')) or J[n]['g']=='D'}
P_=[(0,0,z) for z in(3,6,10)]+[(0,-y,10) for y in(3,6,12,20)]
if 'panel' in __import__('sys').argv:
    for m in G: run(m,P_,OFF)
