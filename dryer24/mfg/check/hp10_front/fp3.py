import cadquery as cq,glob
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={n[:-5]:L(n) for n in glob.glob('*.step')}
def ry(s,x,z): return [(round(e.BoundingBox().ymin,1),round(e.BoundingBox().ymax,1)) for e in cq.Edge.makeLine(cq.Vector(x,-60,z),cq.Vector(x,700,z)).intersect(s).Edges()]
# 덧판 뒤의 돌기 = 앞판보다 뒤 (y>0.05)
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
for n in('control_skin','kick_flap','band_control','band_drawer'):
    s=S[n].intersect(bx(-5,605,.05,20,0,860))
    print(n,'y>0.05:',[[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)] for b in(q.BoundingBox() for q in s.Solids())])
for x,z in((400,700),(300,810),(400,760),(595,700),(599,700),(300,150),(60,95),(300,240),(20,240),(598,150)): print(x,z,{n:ry(S[n],x,z) for n in S if ry(S[n],x,z) and not n.startswith(('door_','glass'))})
T=S['top_panel']
def rz(s,x,y): return [(round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(cq.Vector(x,y,700),cq.Vector(x,y,900)).intersect(s).Edges()]
for y in(.4,1,3,6,8.5,9.5,15,19,21,25,40): print('윗판 x300 y',y,rz(T,300,y),'x100',rz(T,100,y))
mv=lambda s,x,y,z:s.moved(cq.Location(cq.Vector(x,y,z)))
def hit(A,others,vec,steps):
    r={}
    for t in steps:
        a=mv(A,*[v*t for v in vec])
        for n in others:
            v=a.intersect(S[n]).Volume()
            if v>.3: r.setdefault(n,[]).append((t,round(v,1)))
    return r
fr=['front_panel','control_skin','band_control','band_drawer','drawer','kick_flap','knob','key_mat','ui_carrier_fr','controller_pcb']
print('윗판 위로',hit(T,fr,(0,0,1),(0,.3,1,3,6,10,20)))
print('윗판 앞에서 뒤로 뺌',hit(T,fr,(0,1,0),(0,.5,2,5,20)))
for n in('control_skin','band_control','band_drawer','kick_flap'): print(n,'앞으로 뺌',{k:v for k,v in hit(S[n],['front_panel','top_panel','drawer'],(0,-1,0),(0,.3,1,3,5)).items()})
print('서랍 앞으로',hit(S['drawer'],['front_panel','top_panel','control_skin','band_control','band_drawer','door_trim','door_ring'],(0,-1,0),(0,.3,2,5,20,50,100,200,400)))
