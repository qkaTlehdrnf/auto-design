"""경첩 가운데 (막이 높이 안) 에서 문 쇠·플라스틱과 멈춘 딱딱한 부품의 모든 방향 거리, 문 각도마다"""
import cadquery as cq,sys
V=cq.Vector; L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
H=float(sys.argv[1]) if len(sys.argv)>1 else 29
W=cq.Solid.makeBox(90,90,2*H,V(540,-60,530-H)); W2=cq.Solid.makeBox(140,120,2*H,V(520,-60,530-H))
D={n:L(n).intersect(W) for n in('door_inner','glass_rest','door_ring','door_trim','hinge_door')}; F={n:L(n).intersect(W2) for n in('finger_guard','front_panel','hinge_fixed')}
print('각도',list(F)); 
for a in (0,5,10,15,20,25,30,40,60):
    o={}
    for n,s in D.items():
        if not s.Solids(): continue
        t=s.rotate(V(597.5,-22,0),V(597.5,-22,1),a); o[n]=[round(t.distance(q),1) if q.Solids() else None for q in F.values()]
    print(a,o)
