import cadquery as cq,pickle,glob,os
P='/mnt/project-files/dryer27/cad/door540/';D={}
for f in glob.glob(P+'*.step'):
  n=os.path.basename(f)[:-5]
  if n in('hinge_screws_M5x4','tap_box_screw_M3','glass_tape','door_magnet','latch_hook','door_catch','door_switch','door_hall','bowl_sleeve_x6','door_lens_x'):continue
  s=cq.importers.importStep(f).val();b=s.BoundingBox()
  if b.xmax<530: continue
  v,t=s.tessellate(.05,.15);D[n]=([(p.x,p.y,p.z) for p in v],t)
print(sorted(D));os.makedirs('/tmp/w/aw',exist_ok=True);pickle.dump(D,open('/tmp/w/aw/h.pkl','wb'))
