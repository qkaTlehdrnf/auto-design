exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
import numpy as np
R='/mnt/project-files/dryer24/design/step_d2_hp10/'
c=cq.importers.importStep(R+'blank_cover_snap.step').val(); g=cq.importers.importStep(R+'finger_guard_ground.step').val()
print('덮개',bb(c),len(c.Solids()),round(c.Volume()*1.05e-3,1),'g | 막이',bb(g),len(g.Solids()))
cq.exporters.export(cq.Workplane(c),'/tmp/c.stl',tolerance=.02); m=trimesh.load('/tmp/c.stl'); print('닫힘',m.is_watertight)
xs=np.arange(57.75,125,.25); zs=np.arange(362.5,697.6,.25); G=np.array([(x+.013,-20,z+.017) for x in xs for z in zs])
loc,ri,_=m.ray.intersects_location(G,np.tile([0,1.,0],(len(G),1)),multiple_hits=True)
from collections import defaultdict
H=defaultdict(list); [H[i].append(p[1]) for p,i in zip(loc,ri)]
U=[]
for i,v in H.items():
    v=sorted(v)
    v=[a for k,a in enumerate(v) if k==0 or a-v[k-1]>1e-4]
    if len(v)>=4: U.append((G[i][0],G[i][2],round(v[1],2),round(v[2],2)))
U=np.array(U); print('앞뒤로 살이 끊기는 칸 (걸림)',len(U),'넓이 mm2',len(U)*.0625)
if len(U):
    from scipy.ndimage import label
    A=np.zeros((len(xs),len(zs)),int); 
    for x,z,*_ in U: A[int(round((x-57.763)/.25)),int(round((z-362.517)/.25))]=1
    L_,n=label(A,np.ones((3,3)))
    for k in range(1,n+1):
        I=np.argwhere(L_==k)
        if len(I)<4: continue
        s=[u for u in U if L_[int(round((u[0]-57.763)/.25)),int(round((u[1]-362.517)/.25))]==k]; s=np.array(s)
        print('  자리 x %.1f~%.1f z %.1f~%.1f 빈 y %.1f~%.1f 넓이 %.1f'%(s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max(),s[:,2].min(),s[:,3].max(),len(s)*.0625))
for y in(1,2.6,4,6): print('단면 y',y,[bb(s)[:2]+bb(s)[4:] for s in c.intersect(B(40,130,y,y+.02,350,710)).Solids()][:14])
for x,z in((509,443),(509,617)): print('막이 귀',(x,z),[bb(s) for s in g.intersect(B(x-3,x+4,0,6,z-7,z+7)).Solids()])
for x,z in((77,454),(77,606)): print('나사 머리 Ø9.5 h2.75',round(c.intersect(Y(4.75,x,z,2.25,5)).Volume(),1),'남는 살',[bb(s)[2:4] for s in c.intersect(Y(1,x,z,-1,5)).Solids()])
