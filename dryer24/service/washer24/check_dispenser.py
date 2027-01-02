import cadquery as cq, glob  # 서비스) 세제함 통을 빼는 길. washer/cad/parts STEP 사본 폴더에서 돌림
V=cq.Vector; P={f[:-5]:cq.importers.importStep(f).val() for f in glob.glob('*.step')}
def hit(s,skip=()):
    o=[]; b=s.BoundingBox()
    for n,x in P.items():
        c=x.BoundingBox()
        if n in skip or c.xmin>b.xmax or c.xmax<b.xmin or c.ymin>b.ymax or c.ymax<b.ymin or c.zmin>b.zmax or c.zmax<b.zmin: continue
        v=s.intersect(x).Volume()
        if v>1:o.append((n,round(v)))
    return o
S=('dispenser_box','dispenser_lid','top_panel')
b=P['dispenser_box'].BoundingBox()
for n in('dispenser_box','dispenser_lid','spring_rail_L','rail_front','spring_L','overflow_trough','hose_disp','band_control','ui_carrier','pcb_box'):
    c=P[n].BoundingBox(); print(n,[round(v) for v in(c.xmin,c.xmax,c.ymin,c.ymax,c.zmin,c.zmax)])
sk=S+('hose_disp','overflow_trough','hose_overflow','band_control','ui_carrier','ui_pcb','hose_inlet')
for v in((0,-10,0),(0,-40,0),(0,-120,0),(0,0,8),(0,0,20),(10,0,8),(20,0,20),(30,-10,20),(0,0,-20),(0,0,-60),(0,-5,-20),(0,-40,-10)):
    print(v,hit(P['dispenser_box'].translate(V(*v)),sk))
for v in((0,-10,0),(0,-100,0),(0,0,20)): print('뚜껑만',v,hit(P['dispenser_lid'].translate(V(*v)),sk+('dispenser_box',)))
