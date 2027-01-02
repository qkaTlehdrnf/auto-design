import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
V=cq.Vector; L=lambda n:cq.importers.importStep(f'/root/w27/cad/parts/{n}.step').val()
W=cq.Solid.makeBox(140,90,232,V(557.5,-50,414))
dr={n:L(n).intersect(W) for n in('door_inner','glass_rest','scr_bowlh_14','scr_bowlh_-14','earth_tab','door_bowl','glass_seal')}
fx={n:L(n).intersect(cq.Solid.makeBox(200,90,260,V(530,-50,400))) for n in('front_panel','hinge_tap','scr_tap_box','scr_earth_door','hinge_fixed','finger_guard','gasket_ring_front')}
for s in((0,0,0),(1.1,.8,-.9)):
    for a,p in dr.items():
        if not p.Solids(): print(a,'구역 밖'); continue
        o={}
        for b,q in fx.items():
            if not q.Solids(): continue
            d=D(p.translate(V(*s)).wrapped,q.wrapped); P=d.PointOnShape1(1);Q=d.PointOnShape2(1)
            if d.Value()<14: o[b]=(round(d.Value(),2),[round(t,1) for t in(P.X(),P.Y(),P.Z(),Q.X(),Q.Y(),Q.Z())])
        print(s,a,o)
