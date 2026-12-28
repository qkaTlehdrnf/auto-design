import trimesh,numpy as np
D='/mnt/project-files/dryer24/hp10/out/parts/'
L=lambda n:trimesh.load(D+n+'.stl',force='mesh')
for n in('ebox','ebox_lid','main_pcb','ebox_hood','harness_drive','harness_ui','power_cord'):
    m=L(n); print(n,m.bounds.round(1).tolist())
e,l=L('ebox'),L('ebox_lid'); b=e.bounds
# 벽마다 뚫린 곳: 바깥에서 안으로 쏜 선이 막히는지 (덮개 닫은 상태)
u=trimesh.util.concatenate([e,l]); lo,hi=u.bounds
def scan(ax,side,s=2):
    o=[i for i in range(3) if i!=ax]; A=np.arange(lo[o[0]]+3,hi[o[0]]-3,s); B=np.arange(lo[o[1]]+3,hi[o[1]]-3,s)
    g=np.array([[a,c] for a in A for c in B]); O=np.zeros((len(g),3)); O[:,o]=g; O[:,ax]=lo[ax]-5 if side<0 else hi[ax]+5
    d=np.zeros((len(g),3)); d[:,ax]=-side
    loc,ir,_=u.ray.intersects_location(O,d,multiple_hits=False); dep=np.full(len(g),1e3); dep[ir]=abs(loc[:,ax]-O[ir,ax])
    op=dep>12; p=g[op]; print('xyz'[ax],'-' if side<0 else '+','열린 면적 mm2',op.sum()*s*s, '범위',p.min(0).tolist() if len(p) else '',p.max(0).tolist() if len(p) else '')
for ax in range(3):
    for sd in(-1,1): scan(ax,sd)
