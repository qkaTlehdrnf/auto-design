import cadquery as cq
s=cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/hp_module_lower.step').val(); V=cq.Vector
def z(x,y): return [(round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(V(x,y,15),V(x,y,250)).intersect(s).Edges()]
for n,x,y in(('칸막이 창',300,298),('칸막이 창 옆',160,298),('코일 받침 슬롯',300,151),('받침 끝',180,151),('섬프 창',151.5,340),('섬프 덮개',104,340),('앞 옆벽',165,148.5),('오른벽 트기',453.5,200)): print(n,z(x,y))
