import cadquery as cq
V=cq.Vector
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(n+'.step').vals())
P={n:L(n) for n in('tank_drip_tray','overflow_groove','tank_housing','front_panel','water_tank','harness_ui','front_bulkhead')}
def top(n,x,y,z0=660,z1=702):
  e=cq.Edge.makeLine(V(x,y,z0),V(x,y,z1)); r=P[n].intersect(e)
  return [(round(k.BoundingBox().zmin,1),round(k.BoundingBox().zmax,1)) for k in r.Edges()]
for x in(17.5,19.5,35,50,54.3,56,58,59,80,120,148.5):
  print('x',x)
  for y in(2,5,5.5,6.5,8,20,40,55,58,58.9,59.5,60.3,60.9,61.2,61.45,62,64,66):
    o={n:top(n,x,y) for n in('tank_drip_tray','overflow_groove','tank_housing','front_panel','front_bulkhead','water_tank')}; o={a:b for a,b in o.items() if b}
    print('  y',y,o)
