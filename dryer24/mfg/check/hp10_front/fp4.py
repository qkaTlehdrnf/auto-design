import cadquery as cq,glob,math
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
S={n[:-5]:L(n) for n in glob.glob('*.step')}
P='/mnt/project-files/dryer24/hp10/out/parts/'
OUT=('door_outer','door_inner_bowl','door_gasket','door_magnet','hinge_','control_fascia','knob','button_cap','display_lens','controller_pcb','spare_side_plugs','front_panel','top_panel','water_tank','label_rating')
O={}
for f in glob.glob(P+'*.step'):
    n=f.split('/')[-1][:-5]
    if n.startswith(OUT): continue
    s=L(f); b=s.BoundingBox()
    if b.ymin<30: O['hp:'+n]=s
print('앞쪽 hp 부품',list(O))
A={**S,**O}
def T(nm,b,skip=('front_panel',)):
    print(nm,{n:round(b.intersect(s).Volume(),1) for n,s in A.items() if n not in skip and b.intersect(s).Volume()>.05})
T('위 꺾음 10 x17~583',bx(17,583,.8,10.8,841.2,842))
T('위 꺾음 10 x149~583',bx(149,583,.8,10.8,841.2,842))
T('아래 꺾음 10',bx(17,583,.8,10.8,20,20.8))
# 옆판 플랜지와 나사/걸림 탭 자리: 앞판 뒤 옆 (x 17~40), y .8~12
for x0,x1 in((8,16),(17,30),(570,583),(584,592)):
    row=[]
    for z in range(25,840,15):
        h=[n for n,s in A.items() if n!='front_panel' and bx(x0,x1,.85,12,z,z+15).intersect(s).Volume()>.3]
        row.append((z,h))
    free=[z for z,h in row if not h]; print('빈 높이 x',x0,x1,free); print('   막는 것',{q for z,h in row for q in h})
# 덧판 가장자리 틈
for a,b,x,z0,z1 in(('kick_flap','front_panel',30,240,262),('front_panel','control_skin',400,640,670),('front_panel','drawer',30,640,670)):
    print(a,b,[ (z/10,[(round(e.BoundingBox().zmin,2),round(e.BoundingBox().zmax,2)) for e in cq.Edge.makeLine(cq.Vector(x,y,z0),cq.Vector(x,y,z1)).intersect(S[n]).Edges()]) for y in(-2.9,-1.5,-.1) for n in(a,b) for z in[y*10]])
