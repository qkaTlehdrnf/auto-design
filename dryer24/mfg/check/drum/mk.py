import cadquery as cq
p='/mnt/project-files/dryer24/hp10/out/parts/';L=lambda n:cq.importers.importStep(p+n+'.step').val()
rod=cq.Workplane('XZ',origin=(0,61.0,0)).center(491.6,309.7).circle(7).extrude(-53).val()
b=L('roller_bracket_2').fuse(rod);print(b.isValid(),len(b.Solids()));cq.exporters.export(cq.Workplane(b),'g0.step')
k=L('front_bulkhead').intersect(cq.Workplane().box(300,20.5,330,centered=False).translate((300,40.55,250)).val())
a=b.fuse(k).clean();print(a.isValid(),len(a.Solids()));cq.exporters.export(cq.Workplane(a),'g1.step')
