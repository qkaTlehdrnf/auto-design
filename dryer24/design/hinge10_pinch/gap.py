import sys,trimesh,numpy as np
from multiprocessing import Pool
D=sys.argv[1];AX=(597.5,-22.)
L=lambda n:trimesh.load(f'/root/work/{D}/{n}.stl',force='mesh')
def cut(m,zl):      # 가까운 면만
    c=m.triangles_center; lo,hi=m.triangles.min(1),m.triangles.max(1)
    k=(hi[:,2]>530-zl)&(lo[:,2]<530+zl)&(hi[:,0]>AX[0]-60); return m.submesh([np.where(k)[0]],append=True)
F={n:cut(L(n),62) for n in('finger_guard','front_panel','blank_cover') if n!='blank_cover'}
M={n:cut(L(n),62) for n in('door_ring','door_trim','door_bowl')}
def pts(m):
    s,f=trimesh.sample.sample_surface_even(m,60000,seed=1);return s[np.abs(s[:,2]-530)<62]
S={n:pts(m) for n,m in M.items()}
from scipy.spatial import cKDTree
T={n:cKDTree(trimesh.sample.sample_surface(m,400000,seed=2)[0]) for n,m in F.items()}
def job(a):
    t=np.radians(a);c,s=np.cos(t),np.sin(t);o=[a]
    for n,P in S.items():
        d=P[:,:2]-AX;Q=np.c_[AX[0]+c*d[:,0]-s*d[:,1],AX[1]+s*d[:,0]+c*d[:,1],P[:,2]] if SG>0 else np.c_[AX[0]+c*d[:,0]+s*d[:,1],AX[1]-s*d[:,0]+c*d[:,1],P[:,2]]
        for f,tr in T.items():
            for nm,k in(('<=31',np.abs(Q[:,2]-530)<=31),('31-57',(np.abs(Q[:,2]-530)>31)&(np.abs(Q[:,2]-530)<57))):
                if not k.any(): continue
                r,i=tr.query(Q[k]);j=r.argmin();g=tr.data[i[j]];o.append((n[5:],f,nm,round(float(r[j]),1),[round(float(v),1) for v in Q[k][j]-[*AX,530]],[round(float(v),1) for v in g-[*AX,530]]))
    return o
x=S['door_ring'][:,:2]-AX;SG=1
# 열면 문 몸 (축 왼쪽) 이 앞 (-y) 으로 나와야 함
t=np.radians(90);SG=1 if (np.sin(t)*x[:,0]).mean()<0 else -1
if __name__=='__main__':
    for a in(0,5,10,20,30,45,60,75,90,107):
        r=job(a);print(a);[print('  ',*q) for q in r[1:] if q[3]<13]
