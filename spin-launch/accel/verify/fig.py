import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'font.size':10})
d=np.load('/home/user/w/ver/A.npz'); f,a=plt.subplots(1,3,figsize=(15,4.8),gridspec_kw=dict(width_ratios=[1.1,1.5,1.1]))
S=np.linalg.norm(d['sec'],axis=2); lv=np.linspace(0,8,17)
c=a[0].contourf(d['x2'],np.r_[-d['z2'][::-1],d['z2']],np.vstack([S.T[::-1],S.T]),lv,cmap='Blues',extend='max')
xf=float(d['xf']); a[0].add_patch(R((xf-.4,-.8),.4,1.6,fill=0,ec='k'))
for s in(-1,1):
    for z in(.075,.645): a[0].add_patch(R((-.705,s*z-.045),.09,.09,fill=0,ec='#f47230',lw=1.5))
a[0].add_patch(plt.Circle((0,0),.4,fill=0,ec='#666',ls='--')); a[0].text(0,0,'발사체',ha='center'); a[0].text(xf-.2,.84,'레일',ha='center'); a[0].text(-.6,.72,'코일',color='#c04a10')
a[0].set(aspect='equal',xlabel='x (m, 링 바깥쪽 +)',ylabel='z (m)',title='가운데 단면의 자기장 크기'); f.colorbar(c,ax=a[0],label='T')
P=np.linalg.norm(d['pl'],axis=2); c=a[1].contourf(np.r_[-d['y3'][::-1],d['y3']],d['x2'],np.hstack([P[:,::-1],P]),lv,cmap='Blues',extend='max')
a[1].add_patch(R((-6,xf-.4),12,.4,fill=0,ec='k')); a[1].add_patch(R((-4,-.705),8,.09,fill=0,ec='#f47230',lw=1.5))
a[1].set(xlabel='진행 방향 y (m)',ylabel='x (m)',title='코일 중심 높이(z=0.36 m) 평면',ylim=(-1.6,.6)); f.colorbar(c,ax=a[1],label='T')
H=np.abs(d['face'][...,1]); m=d['z']<.8; c=a[2].contourf(d['ys'],d['z'][m],H[:,m].T,12,cmap='Blues'); a[2].set(xlim=(0,6),xlabel='진행 방향 y (m)',ylabel='z (m)',title='레일 앞면에서 진행 방향 자기장\n(와전류 손실의 원인)'); f.colorbar(c,ax=a[2],label='T')
f.suptitle('철심 레일 3D 비선형 해석: 코일 1.9 MA, 틈 50 mm, 흡인력 약 40.6 MN'); f.tight_layout(); f.savefig('field_map.png',dpi=120)
