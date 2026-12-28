import cadquery as cq,glob
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
# 열린 칸과 굽은 관이 위에서 내려오는 통로 (x434~456, y139~300, z30~560)
Z=bx(434,456,139,297,36,560); O=bx(100,472,12,545,21.2,560)
for f in sorted(glob.glob('/tmp/ev2/*.step')):
    n=f.split('/')[-1][:-5]; s=L(f); b=s.BoundingBox()
    if b.xmin<456 and b.xmax>434 and b.ymin<300 and b.ymax>139 and b.zmin<560:
        i=s.intersect(Z); 
        if i.Volume()>.3: c=i.BoundingBox(); print('칸 위아래 통로에',n,round(i.Volume(),1),[round(v,1) for v in(c.xmin,c.xmax,c.ymin,c.ymax,c.zmin,c.zmax)])
for n in('ts_wall_R','ts_wall_R_tpe','hp_module_lower','hp_module_upper','front_panel','side_panel_R','ui_carrier'):
    try: b=L(f'/tmp/ev2/{n}.step').BoundingBox(); print(n,[round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
    except Exception as e: print(n,'없음')
M=L('/tmp/ev2/hp_module_lower.step')
def rx(y,z): return [(round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1)) for e in cq.Edge.makeLine(cq.Vector(425,y,z),cq.Vector(475,y,z)).intersect(M).Edges()]
for z in(34,36.5,38,42,60): print('칸 가장자리 턱 z',z,{y:rx(y,z) for y in(145,200,250,290)})
w=L('/tmp/ev2/ts_wall_R.step'); 
print('벽 아래 배수 구멍?',[ (y,[round(e.BoundingBox().zmin,1) for e in cq.Edge.makeLine(cq.Vector(433,y,30),cq.Vector(433,y,66)).intersect(w).Edges()]) for y in range(142,297,12)])
