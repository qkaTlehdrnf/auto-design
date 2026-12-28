import trimesh,numpy as np
P='/mnt/project-files/dryer24/hp10/out/parts/'
m=trimesh.load(P+'hp_module_lower.stl'); print(m.bounds.round(1).tolist())
# 펌프 흡입 (125,340) 에서 시작해 물 높이별로 벽에 막힌 칸을 채움
g=2.0; x=np.arange(90,440,g); y=np.arange(130,620,g)
def ins(z):
    X,Y=np.meshgrid(x,y,indexing='ij'); return m.contains(np.c_[X.ravel(),Y.ravel(),np.full(X.size,z)]).reshape(X.shape)
from scipy.ndimage import label
prev=0
for z in(22,24,26,28,30,32,35,38,40,42,45,50):
    I=ins(z); L,n=label(~I); k=L[np.argmin(abs(x-125)),np.argmin(abs(y-340))]
    A=(L==k).sum()*g*g if k else 0; q=np.argwhere(L==k) if k else np.zeros((1,2),int)
    print(z,'면적 cm2',A/100, 'x',x[q[:,0].min()],x[q[:,0].max()],'y',y[q[:,1].min()],y[q[:,1].max()] if k else '')
