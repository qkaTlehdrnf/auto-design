"""응력 그림. python3 render.py TAG 제목 상한(MPa) 출력.png mirror(0/1)"""
import pyvista as pv, numpy as np, sys, glob
tag,title,vmax,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
ft=[f for f in glob.glob('/usr/share/fonts/truetype/nanum/*.ttf') if 'NanumGothic.ttf' in f][0]
d=np.load(f'/home/user/w/fea/{tag}.npz'); n=d['nodes']; el=d['el'][d['ti']]
g=pv.UnstructuredGrid(np.c_[np.full(len(el),10),el[:,[0,1,2,3,4,5,6,7,8,9]]].ravel(),np.full(len(el),24),n); g['MPa']=d['vmn']
s=g.extract_surface(algorithm='dataset_surface').triangulate(); m=s.reflect((0,0,1),point=(0,0,0)); 
pv.OFF_SCREEN=True; p=pv.Plotter(window_size=(1500,1150),off_screen=True); p.set_background('white')
a=dict(scalars='MPa',clim=(0,vmax),cmap='turbo',show_scalar_bar=False,smooth_shading=False)
act=p.add_mesh(s,**a); p.add_mesh(m,**a)
c=d['el'][~d['ti']]; q=pv.UnstructuredGrid(np.c_[np.full(len(c),10),c].ravel(),np.full(len(c),24),n).extract_surface(algorithm='dataset_surface').triangulate()
for k in(q,q.reflect((0,0,1),point=(0,0,0))): p.add_mesh(k,color='#c9b28a')
sb=p.add_scalar_bar(title='',vertical=True,position_x=.9,position_y=.15,height=.65,width=.05,color='black',n_labels=6,fmt='%.0f',mapper=act.mapper)
p.view_vector((-.35,-1,.35),(0,0,1)); p.camera.zoom(1.1); p.screenshot(out)
from PIL import Image,ImageDraw,ImageFont
im=Image.open(out).convert('RGB'); d_=ImageDraw.Draw(im); f=lambda k:ImageFont.truetype(ft,k)
d_.rectangle((0,0,1500,60),fill='white'); d_.text((20,12),title,font=f(34),fill='black'); d_.text((1200,130),'폰 미제스 응력 (MPa)',font=f(26),fill='black')
d_.text((20,1110),'갈색: 초전도 도체. 상하 대칭으로 반사해 표시',font=f(24),fill='black'); im.save(out)
