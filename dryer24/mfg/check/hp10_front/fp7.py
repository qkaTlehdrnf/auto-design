import cadquery as cq,glob
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={n[:-5]:L(n) for n in glob.glob('*.step') if n[:-5] not in('drawer','band_drawer')}; S['tank_front']=L('/tmp/t4/tank_front.step')
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def show(nm,b):
    print(nm)
    for n,s in S.items():
        i=b.intersect(s)
        if i.Volume()>.3: q=i.BoundingBox(); print('  ',n,round(i.Volume(),1),[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
show('창 오른쪽 x580~600',bx(580,600,-12,14,778,840))
for n in('controller_pcb','key_mat','button_start','button_power','button_opt_3','control_skin'): q=S[n].BoundingBox(); print(n,round(q.xmin,1),round(q.xmax,1))
show('서랍 위 틈',bx(15,150,-4,14,839,850))
F=S['front_panel']; print('경첩 자리와 서랍 구멍', [(x,sorted((round(e.BoundingBox().ymin,2),round(e.BoundingBox().ymax,2)) for e in cq.Edge.makeLine(cq.Vector(x,-3,692.5),cq.Vector(x,9,692.5)).intersect(F).Edges())) for x in(100,115,118,119.5,121,124,126,130)])
show('윗판과 앞판 사이 x583~600',bx(583,600,-1,14,838,850))
