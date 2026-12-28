# 앞 막대로 들어 앞이 위로 기울 때, 물 구멍이 물에 잠기기 시작하는 각 (칸 모형, 6f 통 속)
import cadquery as cq,trimesh,numpy as np,shapely
s=cq.importers.importStep('/mnt/project-files/dryer24/design/step_tank/cand_6f/tank_body.step').val()
v,f=s.tessellate(.1,.2); m=trimesh.Trimesh([p.toTuple() for p in v],f)
X,Y=np.meshgrid(np.arange(21,146,2.),np.arange(1,561,2.)); pts=[]
for z in np.arange(698,840,2.):
    c=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    ps=sorted([shapely.make_valid(shapely.Polygon(d[:,:2])) for d in c.discrete if len(d)>3],key=lambda q:-q.area)
    g=ps[1]
    for o in ps[2:]: g=g.difference(o)
    k=shapely.contains_xy(g,X,Y); pts.append(np.c_[X[k],Y[k],np.full(k.sum(),z)])
P=np.vstack(pts); print('속 전체 L',len(P)*8/1e6)
for L in (6.4,6.0,5.0,4.5,3.0):
    N=int(L*1e6/8)
    for yc in (308,85):
        out=[]
        for roll in (0,10,-10):
            a0=None
            for a in np.arange(0,121,1.):
                t=np.radians(a); ro=np.radians(roll); up=np.array([np.sin(ro),-np.sin(t)*np.cos(ro),np.cos(t)*np.cos(ro)])
                h=np.sort(P@up); lvl=h[min(N,len(h)-1)]
                rim=min(np.array([42+6*np.cos(q),yc+6*np.sin(q),838.5])@up for q in np.linspace(0,6.28,24))
                if rim<lvl: a0=a;break
            out.append(a0)
        print(L,'L 구멍 y',yc,'잠기기 시작 (앞이 위로) 도, 옆기울기 0/10/-10:',out)
