import cadquery as cq,glob
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={n.split('/')[-1][:-5]:L(n) for n in glob.glob('/tmp/ev/*.step')}
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
W=S['ts_wall_R']; M=S['hp_module_lower']
print('벽 구멍 수',len([f for f in W.Faces() if f.geomType()=='CYLINDER']))
for n in('evaporator','condenser'):
    for x in(431,433,435,437,439,441,443,446,450,454): 
        v=S[n].intersect(bx(x,x+.5,130,310,30,256)); print(n,x,round(v.Volume()*2,1),end=' | ')
    print()
    # 토러스 굽힘 시작
    xs=[round(f.BoundingBox().xmin,2) for f in S[n].Faces() if f.geomType()=='TORUS' and f.BoundingBox().xmin>420]; print('  굽힘 시작 x',min(xs),'개수',len(xs))
def rz(s,x,y): return [(round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(cq.Vector(x,y,10),cq.Vector(x,y,258)).intersect(s).Edges()]
print('칸 바닥 (x,y): 하우징 z'); 
for x in(430,433,436,444,452,454.5,456,460,470): print(x,{y:rz(M,x,y) for y in(136,145,180,212,250,290,300)})
print('바깥 (칸 옆) 받침판·바닥판',{(x,y):(rz(S['hp_pallet'],x,y),rz(S['base_pan'],x,y)) for x in(457,465,475) for y in(180,250)})
print('벽-하우징 거리',round(W.distance(M),2),'벽 아래 z',W.BoundingBox().zmin)
G=['hp_module_lower','hp_module_upper','evaporator','condenser','ts_wall_R','evap_side_foam_1','pipe_suction','pipe_liquid','pipe_discharge','capillary_tube','compressor_R290','hp_pallet']
FX=['ebox','drive_bracket','drum_motor','drum_motor_cradle','drum_motor_pulley','idler_arm','aux_condenser','aux_bracket','rear_bulkhead_leg','condensate_pump','fan_housing_front','fan_housing_rear','harness_drive']
r={}
for g in G:
    for t in(0,3,10,30,60,100,150,220,300):
        m=S[g].moved(cq.Location(cq.Vector(0,0,t)))
        for f in FX:
            b=m.BoundingBox(); c=S[f].BoundingBox()
            if b.xmin<c.xmax and b.xmax>c.xmin and b.ymin<c.ymax and b.ymax>c.ymin and b.zmin<c.zmax and b.zmax>c.zmin:
                v=m.intersect(S[f]).Volume()
                if v>.5: r.setdefault((g,f),[]).append((t,round(v,1)))
for k,v in r.items(): print('넣는 길',k,v)
B=cq.Compound.makeCompound([s for n in('evaporator','condenser') for s in S[n].intersect(bx(433.9,470,130,310,30,256)).Solids()])
for n in S:
    if n not in('evaporator','condenser'): 
        d=B.distance(S[n]); 
        if d<15: print('리턴 벤드에서',n,round(d,1))
