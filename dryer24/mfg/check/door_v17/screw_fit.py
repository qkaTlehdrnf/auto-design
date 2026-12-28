import cadquery as cq,math,glob
D='/mnt/project-files/dryer24/design/step_d2_v17/'
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={n[:-5]:L(n) for n in glob.glob('*.step')}
S2={n:L(D+n+'.step') for n in('latch_hook',)}; S.update(S2)
cy=lambda a,r,y0,y1,rr=230.2: cq.Solid.makeCylinder(r,y1-y0,cq.Vector(300+rr*math.cos(math.radians(a)),y0,530+rr*math.sin(math.radians(a))),cq.Vector(0,1,0))
for a in(45,22,25,27,30,155,160,165,170,175,180,185,190,195,335):
    o={}
    for k,c in(('공구Ø8',cy(a,4,-21.55,60)),('고리받침Ø8.4',cy(a,4.2,-24.9,-21.6)),('기둥Ø6.2',cy(a,3.1,-32.5,-25))):
        for n,s in S.items():
            v=round(c.intersect(s).Volume(),1)
            if v>.05 and not(k!='공구Ø8' and n in('door_ring','door_trim')): o[k+' '+n]=v
    c=cy(a,3.6,-33,-21.6); print(a,o)
