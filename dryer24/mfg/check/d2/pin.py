"""제안 검증: 문 고리에 축과 같은 선으로 Ø6.5 구멍을 내면 Ø5 핀이 아래에서 들어가는가"""
import cadquery as cq
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(f'/root/mfg/d2/step_d2/{n}.step').vals())
cyl=lambda r,a,b:cq.Solid.makeCylinder(r,b-a,cq.Vector(525,-22,a),cq.Vector(0,0,1))
hole=cyl(3.25,440,474)
for n in('door_ring','door_trim'):
    s=L(n);c=s.cut(hole);print(n,'깎인',round(s.Volume()-c.Volume(),1),'핀 길 남은 겹침',round(c.intersect(cyl(2.5,300,474)).Volume(),2),'솔리드',len(c.Solids()),'유효',c.isValid())
for n in('body','kick_flap','control_skin','door_lens','door_bowl','door_gasket'): print(n,'공구 Ø12 아래 길',round(L(n).intersect(cyl(6,300,449)).Volume(),1))
