import cadquery as cq,glob,os
for f in sorted(glob.glob('cad/parts/*.step')):
  n=os.path.basename(f)[:-5]
  try: s=cq.importers.importStep(f); b=s.val().BoundingBox() if len(s.vals())==1 else cq.Compound.makeCompound(s.vals()).BoundingBox()
  except Exception as e: print(n,e);continue
  if b.xmax<480 or b.xmin>680 or b.ymin>20 or b.zmax<395 or b.zmin>665: continue
  cq.exporters.export(s,'stl/'+n+'.stl',tolerance=.03,angularTolerance=.1); print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
