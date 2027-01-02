"""단면 손끼임 (2D). pin(door_polys, body_polys, axis, dias) -> {d: [(각도, 점수, 대표점)]}  probe.py 와 같은 눌림 정의, 입구 조건: 왼쪽(문 손잡이 쪽)이나 앞에서 이어질 것"""
import numpy as np,trimesh,glob,os
from matplotlib.path import Path
from scipy import ndimage as nd
H=.4
def sec(path,z):
    m=trimesh.load(path,force='mesh')
    if not m.bounds[0][2]<z<m.bounds[1][2]: return []
    s=m.section(plane_origin=(0,0,z+.013),plane_normal=(0,0,1))
    return [] if s is None else [l[:,:2] for l in s.discrete]
def ras(polys,X,Y):
    XX,YY=np.meshgrid(X,Y,indexing='ij');q=np.c_[XX.ravel(),YY.ravel()];V=np.zeros(XX.shape,bool)
    for grp in polys:          # grp = 한 부품의 고리들 (홀짝)
        f=np.zeros(len(q),bool)
        for L in grp:
            c=np.all((q>=L.min(0))&(q<=L.max(0)),1)
            if c.any(): f[c]^=Path(L).contains_points(q[c])
        V|=f.reshape(XX.shape)
    return V
def pin(door,body,axis,dias,amax=107,step=1.0,span=4,reach=40,shift=(0,0),ymax=30,full=False):
    px,py=axis;X=np.arange(px-95,px+60,H);Y=np.arange(py-75,ymax,H);XX,YY=np.meshgrid(X,Y,indexing='ij')
    F=ras(body,X,Y);D=ras([[l+np.array(shift) for l in g] for g in door],X,Y)
    def rot(a):
        t=np.radians(-a);dx,dy=XX-px,YY-py;x=px+dx*np.cos(t)-dy*np.sin(t);y=py+dx*np.sin(t)+dy*np.cos(t)
        i,j=np.rint((x-X[0])/H).astype(int),np.rint((y-Y[0])/H).astype(int);ok=(i>=0)&(i<len(X))&(j>=0)&(j<len(Y));r=np.zeros_like(D);r[ok]=D[i[ok],j[ok]];return r
    near=np.hypot(XX-px,YY-py)<=reach;n=int(np.ceil(2.3/H));g=np.arange(-n,n+1)*H;ball=np.add.outer(g**2,g**2)<=2.3**2
    DF=nd.distance_transform_edt(~F)*H;out={d:[] for d in dias};Q=[];lag=int(span/step)
    for a in np.arange(0,amax+.1,step):
        E=nd.distance_transform_edt(~(F|rot(a)))*H;Q.append(E)
        if len(Q)<=lag: continue
        old=Q.pop(0)
        for d in dias:
            for w,now,nxt in(('닫',E,old),('열',old,E)):
                T=near&(now>=d/2)&(DF<d/2+2)&(nxt<d/2)
                if not T.any(): continue
                T&=~nd.binary_dilation(nxt>=d/2,ball)
                if not T.any(): continue
                lab,_=nd.label(now>=d/2);s=np.unique(np.r_[lab[1,:],lab[:,1]]);T&=np.isin(lab,s[s>0])
                if T.any(): k=np.argwhere(T);m=k[len(k)//2];out[d].append((w,float(a),len(k),(round(X[m[0]],1),round(Y[m[1]],1))))
    return out
def show(o): return {d:(sum(t[2] for t in v),(v[0][1],v[-1][1],max(v,key=lambda t:t[2])[3]) if v else '') for d,v in o.items()}
DW=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge_door','hinge_barrel','hinge_pin','pin_plug','plug_lock','hinge_glass','ring_sleeve','glass_','earth_tab','scr_trim','scr_bowl','door_band','bowl_')
def load(d,z,skip=()):
    dr,bd={},{}
    for f in glob.glob(d+'/*.stl'):
        n=os.path.basename(f)[:-4]
        if n in skip: continue
        l=sec(f,z)
        if l: (dr if n.startswith(DW) else bd)[n]=l
    return dr,bd
