# 1727 판 모듈 아래 하우징에서 위로 못 빠지는 자리의 범위를 1.5 mm 격자로 잰다
import trimesh,numpy as np
P='/mnt/project-files/dryer24/hp10/out/parts/'; m=trimesh.load(P+'hp_module_lower.stl')
def scan(nm,x0,x1,y0,y1,s=1.5):
    G=np.array([[x,y] for x in np.arange(x0+.37,x1,s) for y in np.arange(y0+.41,y1,s)]); l,ir,_=m.ray.intersects_location(np.c_[G,np.full(len(G),10.)],np.tile([0,0,1.],(len(G),1)),multiple_hits=True); C={}
    for i in np.unique(ir):
        z=np.unique(l[ir==i][:,2].round(1)); 
        if len(z)>=4: C.setdefault(tuple(z[1:3]),[]).append(G[i])
    for k,v in sorted(C.items(),key=lambda t:-len(t[1]))[:5]: v=np.array(v); print(nm,'빈 층 z',[float(q) for q in k],'점',len(v),'x',v[:,0].min().round(1),v[:,0].max().round(1),'y',v[:,1].min().round(1),v[:,1].max().round(1),flush=True)
scan('코일 받침',195,435,140,165,2.5); scan('왼쪽 물받이',70,102,300,380); scan('펌프 자리',98,154,298,384); scan('뒤 물받이',98,154,384,522); scan('앞 왼벽',150,175,100,170)
d=trimesh.load(P+'cond_rear_divider.stl')
for y in(300,304,308,311,313.5):
    q=d.section(plane_origin=[0,y,0],plane_normal=[0,1,0]); print('지붕 y',y,None if q is None else q.bounds.round(1).tolist())
