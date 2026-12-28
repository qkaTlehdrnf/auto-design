import pyvista as pv,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
tag,title,vmax,out,view,zoom=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4],eval(sys.argv[5]),float(sys.argv[6]); foot=sys.argv[7]
ft='/usr/share/fonts/truetype/nanum/NanumGothic.ttf'
d=np.load(tag+'.npz'); X,H,Q,mat,net=d['X'],d['H'],d['Q'],d['mat'],d['net']; X=X.copy()
n=len(H); coil=np.char.startswith(mat.astype(str),'C')|(mat=='fill')
cells=np.r_[np.c_[np.full(n,8),H[:,:8]].ravel(),np.c_[np.full(len(Q),6),Q[:,[0,1,2,3,4,5]]].ravel()]; ty=np.r_[np.full(n,12),np.full(len(Q),13)]
g=pv.UnstructuredGrid(cells,ty,X); g['s']=net
ti=g.extract_cells(np.where(~coil)[0]).extract_surface(algorithm='dataset_surface'); co=g.extract_cells(np.where(coil)[0]).extract_surface(algorithm='dataset_surface')
p=pv.Plotter(off_screen=True,window_size=(1600,1100)); p.set_background('white')
for m in(ti,ti.reflect((0,0,1),point=(0,0,0))): a=p.add_mesh(m,scalars='s',clim=(0,vmax),cmap='turbo',show_scalar_bar=False)
for m in(co,co.reflect((0,0,1),point=(0,0,0))): p.add_mesh(m,color='#c9b28a')
p.add_scalar_bar(title='',vertical=True,position_x=.91,position_y=.15,height=.65,width=.04,color='black',n_labels=6,fmt='%.0f',mapper=a.mapper)
p.view_vector(view,(0,0,1)); p.camera.zoom(zoom); p.screenshot(out); im=Image.open(out).convert('RGB'); D=ImageDraw.Draw(im); f=lambda k:ImageFont.truetype(ft,k)
D.rectangle((0,0,1600,62),fill='white'); D.text((20,12),title,font=f(34),fill='black'); D.text((1290,100),'요소 평균 응력 (MPa)',font=f(26),fill='black'); D.rectangle((0,1050,1600,1100),fill='white'); D.text((20,1058),foot,font=f(24),fill='black'); im.save(out)
