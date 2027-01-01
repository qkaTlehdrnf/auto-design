# 나사로 다는 닫힌 상자 (겉판 T) CAD: 제자리, 10 mm 위, 180도 돌린 자리에서 닿는 것과 무게
exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
import sys
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
T=1.2; Y1=float(sys.argv[1]) if len(sys.argv)>1 else 16.6
o=B(506,583,5.9,Y1,432,628).cut(B(490,562,0,40,498,562)); i=B(506+T,583-T,5.9+T,Y1-T,432+T,628-T).cut(B(490,562+T,0,40,498-T,562+T))
box=o.cut(i).fuse(B(506+T,541,5.9+T,5.9+T+3,432+T,498-T),B(506+T,541,5.9+T,5.9+T+3,562+T,628-T))
for x,z in((523,606),(523,454),(528,575),(528,485)): box=box.cut(Y(2.5,x,z,0,40))
sp=L('sensor_plug').BoundingBox(); 
for z0,z1 in((432,492),(568,628)):   # 포크: 턱 뒤 혀 + 턱 앞 입술
    box=box.fuse(B(582,592,3.6,4.8,z0,z1),B(582,583,1.0,7.2,z0,z1),B(582,592,1.0,2.2,z0,z1))
V0=box.Volume(); print('조각',len(box.Solids()),'무게 kg',round(V0*7.85e-6,3),'옛 경첩판 네 조각',round((L('hinge_tap_1').Volume()+L('hinge_tap_2').Volume())*7.85e-6,3),'앞판과 겹침',round(box.intersect(L('front_panel')).Volume(),1))
sk=('hinge_tap_1','hinge_tap_2')
r=box.rotate(V(300,0,530),V(300,1,530),180)
MV=('door_catch','door_switch','door_hall','latch_plug','sensor_plug','blank_cover','hinge_fixed','finger_guard')
print('제자리',hit(box,sk)); print('10 위',hit(box.translate(V(0,0,10)),sk+MV+('front_panel',)))
print('돌린 자리: 옮기지 않는 부품',hit(r,sk+MV)); print('  10 위',hit(r.translate(V(0,0,10)),sk+MV+('front_panel',)))
print('돌린 자리: 함께 돌린 부품',[(n,round(v,1)) for n in MV for v in [L(n).rotate(V(300,0,530),V(300,1,530),180).intersect(r).Volume()] if v>.1])
for n in ('front_bulkhead','drum_shell','controller_pcb'):
    if n in BD: print(n,'틈',round(box.distance(L(n)),1))
cq.exporters.export(cq.Workplane(box),'hinge_box.step')
print('막이 두께', bb(L('finger_guard')), [bb(q)[2:4] for q in L('finger_guard').intersect(Y(4,523,606,-10,10)).Solids()],[bb(q)[2:4] for q in L('hinge_fixed').intersect(Y(4,523,606,-10,10)).Solids()])
