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
def flo(name,A,H,rho,t,bot,cnts):
    V=A*H/10; mv=.08*t; cap=.96*1.16*(t+1.6)/10; W=mv*7.5+(cap-mv)*.9+(V-cap)*rho; zc=1.4+t/2; zb=824.8-zc
    z0=zb+(W-pull(t))/A*10; print(name,'무게',round(W,2),'부피',round(V,2),'순 부력 mN',round((V-W)*9.81,1),'여유',round(V/W,2),'신호 때 윗면',round(zb+H,1),'신호 물',round(z0,1),'L',round(Vz(z0),2),'당김',round(pull(t)*9.81,1))
    for sg in(1.4,1.6):
        for c in cnts:
            lo=Vz(z0-sg)+.054*c; hi=Vz(z0+sg)+.062*c; print('   오차',sg,'비움',c,'번: 최소',round(lo,2),'작은 통',round(lo-.12,2),'보통',round(Vz(z0)+.058*c,2),'최대',round(hi,2),'남는 부피',round(Vz(838.5)-hi,2),'최대 물 z',round(float(np.interp(hi-off,cum,ze)),1))
flo('작은 플로트 (자석 5, 폼 0.15)',5.02,15,.15,5,0,(3,4,5))
flo('큰 플로트 (자석 6, 폼 0.30)',5.9,17.1,.30,6,0,(0,1,2,3))
flo('큰 플로트 (자석 5, 폼 0.30)',5.9,17.1,.30,5,0,(0,1,2,3))
