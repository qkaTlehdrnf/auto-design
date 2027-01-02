"""문이 틀어진 자리 (바깥 dx, 뒤 dy) 에서 문 쪽 딱딱한 부품과 막이·고정 경첩·앞판의 모든 방향 거리, 닫힘과 각도마다"""
import cadquery as cq
V=cq.Vector; L=lambda n:cq.importers.importStep(f'/root/w27/cad/parts/{n}.step').val()
W=lambda H,a,b:cq.Solid.makeBox(b-a,100,2*H,V(a,-60,530-H))
G=L('finger_guard'); HF=L('hinge_fixed')
D={n:L(n).intersect(W(80,530,620)) for n in('door_inner','glass_rest','door_ring','hinge_door')}
for dx,dy in((0,0),(1.1,0),(0,.8),(1.1,.8)):
    for a in(0,5,10,20):
        print('바깥',dx,'뒤',dy,a,'도',{n:round(s.rotate(V(597.5,-22,0),V(597.5,-22,1),a).translate(V(dx,dy,0)).distance(G),2) for n,s in D.items()},'누름 테~고정 경첩',round(D['door_inner'].rotate(V(597.5,-22,0),V(597.5,-22,1),a).translate(V(dx,dy,0)).distance(HF),2))
