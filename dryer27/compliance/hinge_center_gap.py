import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,a=plt.subplots(2,5,figsize=(20,8))
for r,(src,nm) in enumerate((('/mnt/project-files/dryer27/compliance/hinge_finger.py','27'),)):
  g={};exec(open(src).read().split('res=[]')[0],g);T,MV,fill,seg,rot,ny,nx,h,ax,xs,ys,X0,X1,Y0,Y1=[g[k] for k in 'T MV fill seg rot ny nx h ax xs ys X0 X1 Y0 Y1'.split()]
  nd=g['nd'];z=530.6;F=np.zeros((ny,nx),bool)
  for n in T:
    if n not in MV:F|=fill(seg(n,z))
  dF=nd.distance_transform_edt(~F)*h;yy,xx=np.mgrid[0:ny,0:nx];o=[]
  for deg in range(0,61,6):
    G=np.zeros((ny,nx),bool)
    for n in MV:
      if n=='hinge_pin':continue
      s=seg(n,z)
      if len(s):G|=fill(rot(s,np.radians(deg)))
    c,s_=np.cos(np.radians(deg)),np.sin(np.radians(deg));u=(xs[xx]-ax[0])*c+(ys[yy]-ax[1])*s_
    k=G&(u<-4)&(np.hypot(xs[xx]-ax[0],ys[yy]-ax[1])<35);o.append((deg,round(float(dF[k].min()),1)))
    if deg in(0,6,18,30,48):
      i=(0,6,18,30,48).index(deg);im=np.ones((ny,nx,3));im[F]=(.2,.3,.8);im[G]=(.9,.4,.2);a[r,i].imshow(im,extent=(X0,X1,Y0,Y1),origin='lower');a[r,i].set_xlim(ax[0]-45,ax[0]+25);a[r,i].set_ylim(-60,10);a[r,i].set_title(f'{nm} {deg}')
  print(nm,o)
plt.tight_layout();plt.savefig('q.png',dpi=55)
