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
A=5.02
def p(d,k=1): 
    mm=1.2*400e-9/(4e-7*np.pi); return k*3*4e-7*np.pi*mm**2/(32*np.pi*(d*1e-3)**4)/9.81e-3
z=lambda dd,k:824.8-3.9+(4.66-p(24.4+dd,k))/A*10
for dd,k in itertools.product((-1,0,1),(.7,1,1.3)): print('윗판 높이',dd,'당김 배',k,'신호 물',round(z(dd,k),2))
n=z(0,1); lo,hi=z(-1,1.3)-n,z(1,.7)-n; sd=lambda i:np.sqrt((z(0,1+.3*i)-n)**2+(z(-i,1)-n)**2+1.3**2)
print('끌림 퍼짐 모두 나쁨',round(lo,2),round(hi,2),'; 전장 기계 오차 ±1.3 까지 제곱합',round(sd(1),2),round(sd(-1),2))
for nm,a,b in(('제곱합',-sd(1),sd(-1)),('모두 나쁨',lo-3,hi+3)):
    for mold in(0,-.12):
        mn=(6.0-Vz(n+a)-mold)/.7; mx=(Vz(838.5)-Vz(n+b)-.3)/1.3
        print(nm,'성형',mold,'신호 때 L',round(Vz(n+a)+mold,2),round(Vz(n)+mold,2),round(Vz(n+b)+mold,2),'더 넣을 양: 적어도',round(max(mn,0),2),'많아도',round(mx,2))
X=.2; print('X=0.2 보통',round(Vz(n)+X,2),'최대',round(Vz(n+sd(-1))+1.3*X,2),'최소',round(Vz(n-sd(1))+.7*X,2),'그때 물 z',round(np.interp(Vz(n+sd(-1))+1.3*X-off,cum,ze),1))
