import trimesh,numpy as np,shapely,sys
for f in ('21','-21'):
    m=trimesh.load(f+'.stl'); print(f,m.is_watertight,m.bounds.round(1).tolist())
    def sec(ax,v):
        o=[0,0,0];n=[0,0,0];o[ax]=v;n[ax]=1; s=m.section(plane_origin=o,plane_normal=n)
        T=np.eye(4); keep=[i for i in range(3) if i!=ax]
        polys=[shapely.Polygon(d[:,keep]) for d in s.discrete if len(d)>3]
        r=shapely.Polygon()
        for p in polys: r=r.symmetric_difference(p.buffer(0))
        return r
    # 왼벽 두께 (진짜 두께: 안쪽 윤곽까지 가장 가까운 거리)
    for z in (700,730,760,775):
        P=sec(2,z); P=max(P.geoms,key=lambda q:q.area) if P.geom_type!='Polygon' else P
        e=P.exterior; h=max(P.interiors,key=lambda q:shapely.Polygon(q).area) if P.interiors else None
        if h is None: print(z,'속 없음');continue
        ys=np.arange(70,545,1.); L=shapely.intersection(e,shapely.box(15,68,29.5,546)); q=[L.interpolate(t) for t in np.arange(0,L.length,1.)]; d=np.array([[p.x,p.y,p.distance(h)] for p in q if p.x<27])
        print('z',z,'바깥 x',d[:,0].min().round(2),d[:,0].max().round(2),'살 최소',d[d[:,2].argmin()].round(2),'최대',d[:,2].max().round(2))
    # z 방향 겹층
    bad=[];n=0
    for x in np.arange(20.7,31,.4):
        P=sec(0,x)
        for y in np.arange(66,545,3.):
            g=shapely.intersection(P,shapely.LineString([(y,690),(y,786)])); k=[a for a in getattr(g,'geoms',[g]) if a.length>.05]; n+=1
            if len(k)>1: bad.append((round(x,1),y,[tuple(round(c,1) for c in (a.bounds[1],a.bounds[3])) for a in k]))
    print('두 층',len(bad),'/',n,bad[::max(1,len(bad)//12)])
    # 바닥 홈 볼록 (y 50~256) 과 골 안면 사이 틈
    for z in (697.5,699):
        P=sec(2,z)
        for y in range(56,252,6):
            g=shapely.intersection(P,shapely.LineString([(15,y),(45,y)])); k=sorted((round(a.bounds[0],2),round(a.bounds[2],2)) for a in getattr(g,'geoms',[g]) if a.length>.05)
            if len(k)>1: print(z,y,k[:3],'틈',round(k[1][0]-k[0][1],2),end='; ')
        print()
