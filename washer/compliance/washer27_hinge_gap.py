import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as X
L=lambda n:cq.importers.importStep(n+'.step').val()
di=L('door_inner');gr=L('glass_rest')
F={n:L(n) for n in('finger_guard','front_panel')}
V=cq.Vector
for s in(1,-1):
 for a in(0,6,12,20,30,45,70,100):
  o=[]
  for dn,d in(('누름테',di),('유리받침',gr)):
   r=d.rotate(V(597.5,-22,0),V(597.5,-22,1),s*a)
   for n,f in F.items():
    e=X(r.wrapped,f.wrapped);p=e.PointOnShape2(1);o.append((dn,n,round(e.Value(),1),(round(p.X()),round(p.Y()),round(p.Z()))))
  print(s*a,o,flush=True)
  if a==0 and s==-1:continue
 
