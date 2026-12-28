import cadquery as cq,glob
P='/mnt/project-files/dryer24/hp10/out/parts/'; D='/tmp/dh3/'
SK=('door_outer','door_inner_bowl','door_gasket','door_magnet','hinge_','control_fascia','knob','button_cap','display_lens','controller_pcb','spare_side_plugs','front_panel','top_panel','water_tank','label_rating','harness_ui')
S={}
for f in glob.glob(P+'*.step'):
    n=f.split('/')[-1][:-5]
    if n.startswith(SK): continue
    s=cq.importers.importStep(f).val(); b=s.BoundingBox()
    if b.ymin<62: S[n]=s
for f in glob.glob(D+'*.step'):
    n=f.split('/')[-1][:-5]
    if n not in('drawer','band_drawer','door_ring','door_trim','door_bowl','knob'): S['D2 '+n]=cq.importers.importStep(f).val()
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def T(nm,b):
    q=b.BoundingBox(); r={}
    for n,s in S.items():
        c=s.BoundingBox()
        if c.xmax<q.xmin or c.xmin>q.xmax or c.ymax<q.ymin or c.ymin>q.ymax or c.zmax<q.zmin or c.zmin>q.zmax: continue
        i=b.intersect(s)
        if i.Volume()>1: e=i.BoundingBox(); r[n]=[round(v) for v in(e.xmin,e.xmax,e.ymin,e.ymax,e.zmin,e.zmax)]
    print(nm,r,flush=True)
# 바닥 가로 길 후보와 오른쪽 세로 길 후보 (굵기 10 + 여유 = 12)
for z in(24,100,120,250): 
    for y in(18,26): T(f'가로 y{y} z{z}',bx(36,586,y-6,y+6,z-6,z+6))
for x in(570,578,584):
    for y in(18,26,34): T(f'세로 x{x} y{y}',bx(x-6,x+6,y-6,y+6,30,800))
T('위 가로',bx(400,586,14,32,800,838))
for n in('ebox','ebox_grommet_hv','ebox_grommet_lv','front_bulkhead','side_panel_R','harness_drive'):
    b=cq.importers.importStep(P+n+'.step').val().BoundingBox(); print(n,[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
