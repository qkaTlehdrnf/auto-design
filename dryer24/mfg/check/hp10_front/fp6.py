import cadquery as cq,glob
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={n[:-5]:L(n) for n in glob.glob('*.step') if n[:-5] not in('drawer','band_drawer')}
P='/mnt/project-files/dryer24/hp10/out/parts/'
for n in('side_panel_L','side_panel_R'): S['hp:'+n]=L(P+n+'.step')
for n in('tank_front','tank_body'): S[n]=L('/tmp/t4/'+n+'.step')
F=S['front_panel']; b=F.BoundingBox(); print([round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],len(F.Solids()))
for f in sorted(F.Faces(),key=lambda f:-f.Area()):
    if f.Area()>40: b=f.BoundingBox(); print(f.geomType(),round(f.Area()),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
def ln(s,p,q,a): return sorted((round(getattr(e.BoundingBox(),a+'min'),2),round(getattr(e.BoundingBox(),a+'max'),2)) for e in cq.Edge.makeLine(cq.Vector(*p),cq.Vector(*q)).intersect(s).Edges())
print('구멍',{k:ln(F,(k[0],-5,k[1]),(k[0],8,k[1]),'y') for k in((12,713),(12,770),(588,713),(588,770),(12,100),(588,100),(12,740))})
print('구멍 옆 x', {z:ln(F,(-1,.4,z),(40,.4,z),'x') for z in(713,770,100,740)}, {z:ln(F,(560,.4,z),(601,.4,z),'x') for z in(713,770,100,740)})
print('서랍 구멍 옆', ln(F,(-1,.4,760),(200,.4,760),'x'), '위아래',ln(F,(80,.4,640),(80,.4,850),'z'))
N=['front_panel','control_skin','skin_tape','band_control','kick_flap','top_panel','blank_cover','ui_carrier_fr','key_mat','controller_pcb','knob','knob_seat','hinge_tap_1','hinge_tap_2','hinge_fixed','finger_guard','door_seal_soft','door_trim','door_ring','flap_magnet_1','flap_magnet_2','tank_front','tank_body']
for i,a in enumerate(N):
    for c in N[:i]:
        v=S[a].intersect(S[c]).Volume()
        if v>.05: print('겹침',a,c,round(v,1))
G=['front_panel','control_skin','ui_carrier_fr','controller_pcb','key_mat']
for t in(2,5,10,20):
    for a in G:
        m=S[a].moved(cq.Location(cq.Vector(0,-t,0)))
        for o in('hp:side_panel_L','hp:side_panel_R'):
            v=m.intersect(S[o]).Volume()
            if v>.3: print('앞에서 끼움',t,a,o,round(v,1))
for a,c in(('skin_tape','front_panel'),('skin_tape','control_skin'),('kick_flap','front_panel'),('tank_front','front_panel'),('tank_front','control_skin'),('control_skin','top_panel'),('blank_cover','front_panel'),('tank_front','top_panel')): print(a,c,'거리',round(S[a].distance(S[c]),2))
b=S['skin_tape'].BoundingBox(); print('테이프',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],round(S['skin_tape'].Volume()/ (b.ymax-b.ymin)/100),'cm2')
b=S['ui_carrier_fr'].BoundingBox(); print('받침 x',round(b.xmin,1),round(b.xmax,1),round(b.zmin,1),round(b.zmax,1))
print('덧판 두께', {k:ln(S['control_skin'],(k[0],-8,k[1]),(k[0],8,k[1]),'y') for k in((300,730),(500,730),(596,730),(151,730),(300,697))})
print('덧판·서랍 뒤 테두리 z', ln(S['control_skin'],(400,-.05,640),(400,-.05,860),'z'))
