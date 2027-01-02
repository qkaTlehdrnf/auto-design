exec(open('sv4.py').read())
k=('kick_plate','guard_plate_R')
g=L('guard_plate_R');b=g.BoundingBox();print('막이 R',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for s in('scr_guard_3','scr_guard_4','scr_guard_1','scr_guard_2'):print(s,drv(s,skip=('kick_plate',)))
N=['base_pan','pump','filter_cap','front_panel','side_panel_R','side_panel_L','hose_overflow','guard_plate_L','scr_front_78','scr_front_415','hose_sump','hose_drain','base_drain','scr_guard_2']
N=[n for n in N if n in J]
def path(part,skip,ys,zs,N):
    free=set()
    for y in ys:
        for z in zs:
            if not hit(L(part).translate(V(0,y,z)),skip,th=3,names=N):free.add((y,z))
    seen={(0,0)};q=[(0,0)]
    dy=abs(ys[1]-ys[0]);dz=abs(zs[1]-zs[0])
    while q:
        y,z=q.pop()
        for a in(-dy,0,dy):
            for c in(-dz,0,dz):
                n=(y+a,z+c)
                if n in free and n not in seen:seen.add(n);q.append(n)
    return min(seen),sorted(seen)[:3],len(free)
al=[n for n in J if L(n).BoundingBox().ymin<200 and L(n).BoundingBox().zmin<200]
print('막이 길',path('guard_plate_R',k,range(0,-43,-3),range(-6,31,3),al))
print('막이 첫 걸음',[(d,hit(g.translate(V(*d)),k)) for d in((0,-2,0),(0,-5,0),(0,-20,0),(0,-3,3),(0,-3,-3))])
print('펌프 나사',drv('scr_pump_1',skip=k),drv('scr_pump_1',skip=k,rad=4))
ps=k+('pump','filter_cap','filter_cap_seal','pump_cover','pump_grommet_1','pump_grommet_2','hose_sump','hose_drain','hose_drain_small')
print('펌프 걸음',[(d,hit(L('pump').translate(V(*d)),ps)) for d in((0,-3,0),(0,-10,0),(0,-20,0),(0,-50,0),(0,-100,0),(0,-170,0))])
print('펌프 길',path('pump',ps,range(0,-171,-6),range(0,19,3),al))
print('덮개 길',[(d,hit(L('pump_cover').translate(V(*d)),ps)) for d in((0,-20,0),(0,-100,0),(0,-170,0))])
# 호스 조임쇠 자리에 손: 펌프를 20·60 앞으로 뺀 뒤
for n in('hose_sump','hose_drain'):
    d=L(n).distance(L('pump'));print(n,'펌프와',round(d,2))
print([ (n,J[n]['proc'][:100]) for n in J if 'guard_plate' in n or 'drain' in n or 'small' in n])
