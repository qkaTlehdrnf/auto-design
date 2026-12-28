# 모듈 부품을 세로로 층 세기 (메시)
import trimesh,numpy as np,sys
P='/mnt/project-files/dryer24/hp10/out/parts/'
for n,st in(('sump_cover',4),('cond_rear_divider',1.6),('hp_module_lower',6)):
    m=trimesh.load(P+n+'.stl'); b=m.bounds; X=np.arange(b[0][0]+.83,b[1][0],st if n!='cond_rear_divider' else 6); Y=np.arange(b[0][1]+.71,b[1][1],st)
    G=np.array([[x,y] for x in X for y in Y]); o=np.c_[G,np.full(len(G),b[0][2]-5)]; dirs=np.tile([0,0,1.],(len(G),1))
    loc,ir,_=m.ray.intersects_location(o,dirs,multiple_hits=True); bad=[]
    for i in np.unique(ir):
        z=np.unique(loc[ir==i][:,2].round(2)); 
        if len(z)>=4: bad.append((G[i][0],G[i][1],z.tolist()))
    print(n,b.round(1).tolist(),'광선',len(G),'두 층',len(bad))
    from collections import defaultdict
    g=defaultdict(list)
    for x,y,z in bad: g[(int(x//40)*40,int(y//40)*40)].append(z)
    for k in sorted(g): print('  ',k,len(g[k]),g[k][0],flush=True)
