# 통을 얼마나 키울 수 있나: 앞판과 하우징 사이 (y7~39) 를 4 mm 칸으로 나눠, 위로 곧게 들어 문 입구까지 나오는 빈 칸만 셈 (위 한계값)
import trimesh,numpy as np,glob,os,sys
H=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1] if len(sys.argv)>1 else H+"/../out/parts/"
from shapely.geometry import Polygon
from matplotlib.path import Path
X=np.arange(22,580,4.); Z=np.arange(90,520,4.); Y=np.arange(8,39,4.)
occ={"몸통":np.zeros((len(Y),len(X),len(Z)),bool),"문":np.zeros((len(Y),len(X),len(Z)),bool)}
gx,gz=np.meshgrid(X,Z,indexing="ij"); pts=np.c_[gx.ravel(),gz.ravel()]
who={}
fs=[f for f in glob.glob(D+"/*.stl") if not os.path.basename(f).startswith(("lint_","hp_module_upper","FAST__"))]+[H+"/parts/%s.stl"%k for k in("hp_module_upper","lint_housing","drive_motor","bin_hall")]
for f in fs:
    k=os.path.basename(f)[:-4]; m=trimesh.load(f); lo,hi=m.bounds
    if hi[1]<7 or lo[1]>39.9: continue
    g="문" if k.startswith(("door_","glass")) else "몸통"
    for i,y in enumerate(Y):
        s=m.section(plane_origin=[0,y+.01,0],plane_normal=[0,1,0])
        if s is None: continue
        c=np.zeros(len(pts),bool)
        for e in s.discrete:
            if len(e)>3: c^=Path(e[:,[0,2]]).contains_points(pts)
            # 얇은 벽: 선이 지나는 칸도 막음
            q=trimesh.path.segments.resample(np.stack([e[:-1],e[1:]],1),2).reshape(-1,3) if len(e)>1 else e
            a=np.round((q[:,0]-X[0])/4).astype(int); b=np.round((q[:,2]-Z[0])/4).astype(int); o=(a>=0)&(a<len(X))&(b>=0)&(b<len(Z)); occ[g][i,a[o],b[o]]=True
        occ[g][i]|=c.reshape(gx.shape); who.setdefault(k,0); who[k]+=int(c.sum())
body,door=occ["몸통"],occ["문"]
top=int((348-Z[0])/4)
up=np.zeros_like(body)   # 이 칸에서 z348 까지 위가 모두 빔 (문은 열림)
run=np.ones(body.shape[:2],bool)
for j in range(top,-1,-1): run&=~body[:,:,j]; up[:,:,j]=run
ok=up&~door
for a,b,n in((160,434,"지금 폭"),(22,580,"끝에서 끝")):
    o=ok[:,(X>=a)&(X<=b)]; print(n,"빈 칸 L %.2f"%(o.sum()*64/1e6),"그 가운데 z257 아래 %.2f"%(o[:,:,Z<257].sum()*64/1e6),"z329 위 %.2f"%(o[:,:,Z>329].sum()*64/1e6))
col=ok.sum((0,2))*64/1e3/4
print("x 마다 cm2 (z-y 빈 넓이):",{int(x):round(v*1.0,0) for x,v in list(zip(X,col))[::6]})
low=[(int(X[i]),[int(Z[np.where(ok[j,i])[0][0]]) if ok[j,i].any() else None for j in(0,4,7)]) for i in range(0,len(X),8)]
print("가장 낮은 빈 z (y8, y24, y36):",low)
print("막는 부품",sorted(who,key=lambda k:-who[k])[:14])
