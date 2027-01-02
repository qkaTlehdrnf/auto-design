import cadquery as cq,glob,os
K=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge','pin_plug','plug_lock','ring_sleeve','glass_','earth_','scr_trim','scr_bowlh','scr_hfix','scr_tap','scr_earth','front_panel','finger_guard','guard_sleeve','door_gasket','bowl_sleeve','scr_bowl_')
os.makedirs('/root/pq/stl',exist_ok=True)
for f in glob.glob('/root/w27/cad/parts/*.step'):
    n=os.path.basename(f)[:-5]
    if n.startswith(K): cq.exporters.export(cq.Workplane(obj=cq.importers.importStep(f).val()),f'/root/pq/stl/{n}.stl',tolerance=.05,angularTolerance=.1)
