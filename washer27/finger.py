"""닫힌 문의 경첩 쪽 손가락 틈: 문 안쪽 쇠·플라스틱과 멈춘 딱딱한 부품의 앞뒤 거리 (고무 제외)"""
import cadquery as cq
V=cq.Vector; L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
D={n:L(n) for n in('door_ring','door_inner','glass_rest','hinge_door')}; F={n:L(n) for n in('finger_guard','front_panel','hinge_fixed')}
def rng(s,x,z): return [(q.BoundingBox().ymin,q.BoundingBox().ymax) for q in s.intersect(cq.Solid.makeBox(.2,90,.2,V(x,-45,z))).Solids()]
m=[]
for z in range(500,561,6):
    for x in range(576,598,2):
        d=max([(r[1],n) for n,s in D.items() for r in rng(s,x,z)],default=None); f=min([(r[0],n) for n,s in F.items() for r in rng(s,x,z)],default=None)
        if d and f: m.append((round(f[0]-d[0],1),x,z,d[1],f[1]))
m.sort(); print(m[:6])
i=L('door_inner'); g=F['finger_guard']; print('누름 테와 막이 가장 가까운 거리',round(i.distance(g),1),'덩어리',len(i.Solids()),'g',round(i.Volume()*7.85e-3))
