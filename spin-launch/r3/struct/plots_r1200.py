import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,os,sys
from matplotlib.collections import PolyCollection
plt.rcParams['font.family']='NanumGothic'; plt.rcParams['axes.unicode_minus']=False
W='/home/user/w/r3s/'; S='/mnt/project-files/spin-launch/r3/struct/'; cm=plt.get_cmap('viridis')
def warm(ax,t,y0,ttl):
    d=np.load(W+t+'.npz'); X,H,Q,pk=d['X'],d['H'],d['Q'],d['pk']; nh=len(H); P=[];V=[]
    for A,n,o in((H,4,0),(Q,3,nh)):
        yc=X[A[:,:2*n],1]; k=np.where((yc.min(1)<y0)&(yc.max(1)>y0))[0]
        for i in k: P.append(X[A[i,:n]][:,[0,2]]); V.append(pk[o+i])
    c=PolyCollection(P,array=np.array(V),cmap=cm,clim=(0,733),edgecolors='face',linewidths=.2); ax.add_collection(c); ax.set_xlim(-660,470); ax.set_ylim(-10,745); ax.set_aspect('equal'); ax.set_title(ttl,fontsize=11); ax.set_xlabel('X (mm, 바깥쪽이 +)'); return c
u,c=sys.argv[1:3]; cold=sys.argv[3]
f,a=plt.subplots(1,2,figsize=(14,5.2),constrained_layout=True)
warm(a[0],u,-2970,'정상 회전(375 g, 코일 힘 고름): 리브 단면'); k=warm(a[1],c,-2970,'비상 받침 접촉 13 MN(어깨 두 줄): 리브 단면'); a[0].set_ylabel('Z (mm)')
a[1].annotate('받침 띠 150 mm',xy=(-455,640),xytext=(-280,690),arrowprops=dict(arrowstyle='->')); f.colorbar(k,ax=a,label='국부 응력 (MPa, 한도 733)'); f.savefig(S+'warm_r1200.png',dpi=130)
d=np.load(W+cold+'.npz'); X,H,Q,pk,mat=(d[q] for q in('X','H','Q','pk','mat')); nh=len(H); f,a=plt.subplots(1,2,figsize=(14,5.2),constrained_layout=True)
ti=~np.isin(mat,['C','ins','strap']); 
def front(ax):
    P=[];V=[]; xm=X[:,0].min()
    for A,n,o in((H,4,0),(Q,3,nh)):
        for i in range(len(A)):
            v=X[A[i,:2*n]]
            if ti[o+i]:
                m=np.isclose(v[:,0],xm,atol=.01)
                if m.sum()>=3:
                    q=v[m][:,1:]; q=q[np.argsort(np.arctan2(*(q-q.mean(0)).T))]; P.append(q); V.append(pk[o+i])
    ax.add_collection(PolyCollection(P,array=np.array(V),cmap=cm,clim=(0,733),edgecolors='face',linewidths=.2)); ax.set_xlim(3095,4005); ax.set_ylim(-5,703); ax.set_aspect('equal'); ax.set_title('코일 상자 앞판과 둥근 끝',fontsize=11); ax.set_xlabel('Y (mm, 썰매 좌표)'); ax.set_ylabel('Z (mm)')
front(a[0]); P=[];V=[]; y0=float(sys.argv[4]) if len(sys.argv)>4 else 3526.
for A,n,o in((H,4,0),(Q,3,nh)):
    v=X[A[:,:2*n]]; k=np.where((v[...,1].min(1)<y0)&(v[...,1].max(1)>y0)&(v[...,2].max(1)<150))[0]
    for i in k:
        w=v[i]; q=np.unique(np.round(w[:,[2,0]],2),axis=0); q=q[np.argsort(np.arctan2(*(q-q.mean(0)).T))]; P.append(q); V.append(pk[o+i] if ti[o+i] else np.nan)
k=PolyCollection(P,array=np.ma.masked_invalid(V),cmap=cm.with_extremes(bad='#e3e1da'),clim=(0,733),edgecolors='#777',linewidths=.3); a[1].add_collection(k); a[1].set_xlim(-5,150); a[1].set_ylim(-717,-560); a[1].set_aspect('equal'); a[1].set_title('가운데 칸 단면: 앞판-웹 모서리 반지름 24 mm (회색은 도체와 절연)',fontsize=11); a[1].set_xlabel('Z (mm)'); a[1].set_ylabel('X (mm, 모델 좌표)')
f.colorbar(k,ax=a,label='국부 응력 (MPa, 한도 733)'); f.savefig(S+'cold_r1200.png',dpi=130)
