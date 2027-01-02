"""미국 용량 어림 (부록 J, 3.1: 앞문형은 문과 고무가 닿는 가장 높은 자리까지, 유리·고무·살·뒤판 오목을 뺌). 2 mm 격자. 물로 잰 값 아님. -> capacity.json"""
import numpy as np,json,cadquery as cq,trimesh,sys
from scipy.spatial import Delaunay
from spec import *
def mesh(n):
    v,f=cq.importers.importStep(f'cad/parts/{n}.step').val().tessellate(.3,.2); return trimesh.Trimesh([(a.x,a.y,a.z) for a in v],f)
M={n:mesh(n) for n in ('door_bowl','door_gasket','drum_front','drum_back','lifter_1','lifter_2','lifter_3')}
for n,m in M.items(): print(n,m.bounds.round(1).tolist())
h=float(sys.argv[1]) if len(sys.argv)>1 else 2.
# 꼴은 (살 빼고) 축대칭: 위 반쪽 단면 (x=CX, z>CZ) 을 잘라 반지름마다 봄 (고무·유리 모두)
def prof(m,ang):
    d=np.array([np.cos(ang),0,np.sin(ang)]); s=m.section(plane_origin=[CX,0,CZ],plane_normal=[-d[2],0,d[0]]); 
    P=s.to_2D()[0] if False else s
    segs=np.vstack([np.stack([e[:-1],e[1:]],1) for e in s.discrete]); u=(segs-[CX,0,CZ])@d; return np.stack([u,segs[...,1]],-1)
def inside(segs,R,Y):      # 반직선 세기: r 방향 바깥으로
    c=np.zeros(R.shape,int)
    for (r1,y1),(r2,y2) in segs:
        if y1==y2: continue
        t=(Y-y1)/(y2-y1); k=((y1<=Y)&(Y<y2))|((y2<=Y)&(Y<y1)); c+=k&(r1+t*(r2-r1)>R)
    return c%2==1
ang=np.pi/2; r=np.arange(h/4,R_DR,h/2); y=np.arange(0,Y_DB,h/2)+.01; R,Y=np.meshgrid(r,y)
glass=inside(prof(M['door_bowl'],ang),R,Y); gk=inside(prof(M['door_gasket'],ang),R,Y); fr=inside(prof(M['drum_front'],ang),R,Y); bk=inside(prof(M['drum_back'],ang),R,Y)
w=2*np.pi*R*(h/2)**2/1e6
# 입술 끝 (유리에 닿는 자리): 고무 가운데 유리와 1 mm 안인 점의 가장 뒤쪽... 가장 앞쪽 둘 다 냄
from scipy.ndimage import distance_transform_edt
d=distance_transform_edt(~glass)*h/2; t=gk&(d<1.5); print('닿는 자리 y',Y[t].min(),Y[t].max(),'r',R[t].min(),R[t].max())
yc=Y[t].min()
gin=np.full(len(y),172.0)
for i in range(len(y)):
    k=gk[i].nonzero()[0]
    if len(k): gin[i]=min(172.0,r[k[0]])
free=np.zeros_like(R,bool)
for i in range(len(y)):
    lim=R_DR if y[i]>Y_DF else (R_DO if y[i]>Y_DF-8 else gin[i])
    g=glass[i].nonzero()[0]; lo=r[g[-1]] if len(g) else 0        # 유리 바깥 면 밖이 옷 자리 (그릇 속은 뺌)
    b=bk[i].nonzero()[0]
    free[i]=(R[i]<lim)&(y[i]>yc)&(R[i]>lo)
    if y[i]<M['door_bowl'].bounds[1][1] and not len(g): free[i]=False
    if len(b): free[i]&=R[i]>r[b[-1]] if y[i]<Y_DB-.1 and r[b[-1]]<200 else True
drum=w[free&(Y>Y_DF)].sum(); front=w[free&(Y<=Y_DF)].sum()
# 들어 올림 살: 드럼 벽에서 바깥 꼴까지 볼록 껍질
lf=0
for n in ('lifter_1','lifter_2','lifter_3'):
    m=M[n]; hl=Delaunay(m.vertices); b=m.bounds; G=np.stack(np.meshgrid(*[np.arange(b[0][i],b[1][i],3) for i in range(3)],indexing='ij'),-1).reshape(-1,3)
    k=(hl.find_simplex(G)>=0)&(np.hypot(G[:,0]-CX,G[:,2]-CZ)<R_DR)&(G[:,1]>Y_DF)&(G[:,1]<Y_DB); lf+=k.sum()*27/1e6
V=drum+front-lf; q=dict(드럼_L=round(drum,2),드럼앞_L=round(front,2),살_L=round(lf,2),합_L=round(V,2),합_cuft=round(V/28.3168,3),원통만_cuft=round(V_DR/28.3168,3)); print(q); json.dump(q,open('capacity.json','w'),ensure_ascii=False,indent=1)
