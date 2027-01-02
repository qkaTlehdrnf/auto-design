"""문 고무 접힘이 수조와 함께 흔들릴 때 (앞 끝은 앞판, 뒤 끝은 수조; 사이는 길이에 비례해 따라감) 앞추·앞판·유리까지 가장 가까운 거리. 쓰기: gasket_swing.py [배율]"""
import numpy as np,json,sys; from scipy.spatial import cKDTree; from spec import *; import cadquery as cq
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.2
OUTL=[(241,22.5),(238,26.5),(235,28.5),(212,30.5),(207,33),(206,36),(206.5,46),(219.9,62.5),(219.9,70)]; INL=[(229,23),(231.5,24),(231,25.8),(229,26.8),(211.2,28.6),(205,31.6),(204,36),(204.5,46.7),(217.3,63.2),(216,70)]
def line(P,n=60):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],s/d[-1]
A=np.radians(np.arange(0,360,1.0)); import os; os.environ['OMP_NUM_THREADS']='1'; L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
def pts(P): p,f=line(P); return np.stack([CX+p[:,0]*np.cos(A)[:,None],np.broadcast_to(p[:,1],(360,len(p))),CZ+p[:,0]*np.sin(A)[:,None]],-1),f
def rot(p): 
    r=np.array(p[3:])*K; t=np.linalg.norm(r); 
    if t<1e-12: return np.eye(3)
    k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def cloud(s): 
    import trimesh; v,t=s.tessellate(.2,.2); m=trimesh.Trimesh([q.toTuple() for q in v],t); n=min(400000,int(m.area/1.0)); q=trimesh.sample.sample_surface(m,n,seed=1)[0]; return q
CH=float(sys.argv[2]) if len(sys.argv)>2 else 27.0      # 앞추 안쪽 앞 모서리 비스듬히 깎은 폭
CL=float(sys.argv[3]) if len(sys.argv)>3 else 33.0      # 왼쪽 위 (99~172도) 만 따로
def ring_(c,a): pr=line([(262,40),(231.7+c,40),(231.7,40+c),(231.7,81)],50)[0]; ca=np.radians(a); return np.stack([CX+pr[:,0]*np.cos(ca)[:,None],np.broadcast_to(pr[:,1],(len(ca),50)),CZ+pr[:,0]*np.sin(ca)[:,None]],-1).reshape(-1,3)
aa=[a for a in np.arange(0,360,1.0) if min(abs(a-90),abs(a-270))>=8.8]; cw=np.vstack([ring_(CL,[a for a in aa if 90<a<172]),ring_(CH,[a for a in aa if not 90<a<172])]); cw=cw[~((cw[:,0]<162)&(cw[:,1]<60)&(cw[:,2]>CZ-66)&(cw[:,2]<CZ+56))]      # 문 잠금 자리 파임
gl=cKDTree(cloud(L('door_bowl'))); fp=cloud(L('front_panel')); fp=cKDTree(fp[np.hypot(fp[:,0]-CX,fp[:,2]-CZ)<270])
PO=[np.array(p) for r in json.load(open('calc/dyn.json')).values() for p in r['poses']][int(os.environ.get('I0',0))::int(os.environ.get('ST',1))]; out=[]; bad=[]; (O,f),(I,_)=pts(OUTL),pts(INL)
for i,p in enumerate(PO):
    M=rot(p); T=np.array(p[:3])*K; mv=lambda X,f:X+((X@M.T+T)-X)*f[None,:,None]
    o,q=mv(O,f).reshape(-1,3),mv(I,f).reshape(-1,3); c=cw@M.T+T; d,j=cKDTree(c).query(o,workers=4); g,_=gl.query(q[::3],workers=4); k=d.argmin(); h,_=fp.query(mv(O,f)[:,12:].reshape(-1,3))
    from shapely.geometry import Polygon,Point      # 뚫음: 같은 각도의 고무 단면 안 또는 안쪽 (유리 쪽) 인지
    import shapely; oo=mv(O,f); cr=np.hypot(c[:,0]-CX,c[:,2]-CZ); a=np.round(np.degrees(np.arctan2(c[:,2]-CZ,c[:,0]-CX))).astype(int)%360; pen=False
    for z_ in range(0,360,2):
        m=a==z_
        if m.any():
            L_=oo[z_]; P=Polygon(np.vstack([np.c_[np.hypot(L_[:,0]-CX,L_[:,2]-CZ),L_[:,1]],[(100,90),(100,15)]])); pen|=bool(shapely.contains_xy(P.buffer(0),cr[m],c[m][:,1]).any())
    bad.append((round(float(-d.min() if pen else d.min()),2),i,[round(float(x),1) for x in p[:3]],o[k].round().tolist(),round(float(np.degrees(np.arctan2(cw[j[k],2]-CZ,cw[j[k],0]-CX))))))
    ex=np.linalg.norm(np.diff(mv((O+I)/2,f),axis=1),axis=-1).sum(1)
    st=np.linalg.norm(mv(O,f)[:,-1]-mv(O,f)[:,0],axis=-1).max()
    out.append((-d.min() if pen else d.min(),g.min(),h.min(),st)); 
o=np.array(out); print('배율',K,'앞추까지 (음수 = 뚫음)',o[:,0].min().round(2),'자세마다',o[:,0].round(1)); print('유리까지',o[:,1].min().round(2),'앞판까지',o[:,2].min().round(2),'앞뒤 끝 사이 가장 긴 거리',o[:,3].max().round(1),'접힘 편 길이',round(float(np.hypot(*np.diff(line(OUTL)[0],axis=0).T).sum()),1))

print('나쁜 자세',sorted(bad)[:12]); print('3 미만',sum(b[0]<3 for b in bad),'/',len(bad))
