"""접지선이 접혀 있을 자리 (닫힌 문): 반지름 232.8~238.5, y -4.6~-0.3, -29~-47도 가 비었는지, 단자 자리 겹침"""
import json; exec(open('b_head.py').read()); i=open('b_body.py').read(); ls=i[i.index('def ringsec'):].split('\n'); f=[ls[0]]
for l in ls[1:]:
    if l and not l[0].isspace(): break
    f.append(l)
exec('\n'.join(f)); L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
R=ringsec(-47,-31,232.8,238.5,-4.6,-.3); T=L('earth_tab')
for n in ('door_ring','door_inner','glass_seal','glass_rest','door_bowl','front_panel','door_gasket','finger_guard','hinge_fixed','hinge_door','hinge_tap','scr_bowl_-60','scr_bowlh_-14','earth_nut','scr_earth_door'):
    s=L(n); print(n,round(s.intersect(R).Volume(),1),[round(v,1) for q in s.intersect(R).Solids() for v in (q.BoundingBox().xmin,q.BoundingBox().xmax,q.BoundingBox().ymin,q.BoundingBox().ymax,q.BoundingBox().zmin,q.BoundingBox().zmax)],round(s.intersect(T).Volume(),1))
