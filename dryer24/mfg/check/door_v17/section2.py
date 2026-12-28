import cadquery as cq,math,glob
S={}
for n in glob.glob('*.step'):
    s=cq.importers.importStep(n).solids().vals(); S[n[:-5]]=cq.Compound.makeCompound(s); b=S[n[:-5]].BoundingBox()
    if n.startswith(('glass','door_trim','door_lens','door_ring')): print(n,[round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],len(s),round(S[n[:-5]].Volume()/1000,2)); 
    if 'pads' in n:
        for q in s: c=q.Center(); print('  조각 각도 %.0f'%(math.degrees(math.atan2(c.z-530,c.x-300))%360),'부피',round(q.Volume()/1000,2))
def v(a,b):
    try: return round(a.intersect(b).Volume(),1)
    except Exception as e: return -1
K=list(S)
for i,a in enumerate(K):
    for b in K[i+1:]:
        if 'glass' in a+b or 'trim' in a+b or 'lens' in a+b:
            x=v(S[a],S[b]); 
            if x>.05: print('겹침',a,b,x)
cy=lambda x,z,r,y0,y1: cq.Solid.makeCylinder(r,y1-y0,cq.Vector(x,y0,z),cq.Vector(0,1,0))
for a in(45,75,105,135,225,255,285,315):
    x,z=300+230.2*math.cos(math.radians(a)),530+230.2*math.sin(math.radians(a)); t=cy(x,z,4,-21.55,60); print(a,'Ø8',{n:v(t,S[n]) for n in K if v(t,S[n])>0},end=' ')
print()
def ray(s,r,a):
    p=cq.Vector(300+r*math.cos(a),-45,530+r*math.sin(a)); c=cq.Edge.makeLine(p,p+cq.Vector(0,40,0)).intersect(s); return [(round(e.BoundingBox().ymin,2),round(e.BoundingBox().ymax,2)) for e in c.Edges()]
for d in(90,45,0,30):
    for r in(215,219,221,222.5,224,225.2,226,227,227.5): print(d,r,{n:ray(S[n],r,math.radians(d)) for n in S if n[:5]in('glass','door_') and ray(S[n],r,math.radians(d))})
