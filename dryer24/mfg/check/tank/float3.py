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

import itertools
zs=np.arange(698,840,2.); ar=np.array([(P[:,2]==z).sum()*4 for z in zs]); cum=np.r_[0,np.cumsum(ar*2)]/1e6; ze=np.r_[697,zs+1]
k0=np.interp(833,ze,cum); off=6.38-k0; Vz=lambda z:np.interp(z,ze,cum)+off   # 새 통 6.38 L (z833) 에 맞춤
print('z833',round(k0,2),'z838.5까지',round(Vz(838.5),2),'z827',round(Vz(827.),2))

def pull(t,lift=0): m=1.2*(80*t)*1e-9/(4e-7*np.pi); return 3*4e-7*np.pi*m**2/(32*np.pi*((24.4-lift)*1e-3)**4)/9.81e-3

print('천장 839.7, 신호 때 플로트 윗면은 천장에서 1.8 mm 아래까지 (전장: 신호-막음 순서 오차 모두 나쁨 ±1.8)')
A,H,t=5.9,17.1,5; V=A*H/10; mv=.4; cap=.96*1.16*(t+1.6)/10; zc=3.9
for top in(837.9,839.7):
    for rho in(.15,.20,.30,.36,.39,.42,.45):
        W=mv*7.5+(cap-mv)*.9+(V-cap)*rho; zb=top-H; ms=zb+zc; q=pull(t,ms-824.8); z=zb+(W-q)/A*10; pt=pull(t,839.7-H+zc-824.8)*1.3
        print(top,'폼',rho,'무게',round(W,2),'순 부력 mN',round((V-W)*9.81,1),'센서',round(ms+.4,1),'신호 물',round(z,1),'L',round(Vz(z),2),'이른 쪽 -1.6',round(Vz(z-1.6),2),'작은 통',round(Vz(z-1.6)-.12,2),'늦은 최악 +4.1 물 z',round(z+4.1,1),'내려오는 힘 mN',round((W-pt)*9.81,1))
