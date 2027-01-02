"""응력 그림: 드럼 회전체(편심 0.25 kg 앞, 팔 사이)와 수조 뒤(한 바퀴 진폭)."""
import numpy as np,pyvista as pv,os
H0=os.path.dirname(os.path.abspath(__file__)); pv.OFF_SCREEN=True
def go(f,key,cl,ttl,pos,fn,mask=None):
    z=np.load(H0+'/fea/'+f); E=z['E']; X=z['X']
    if mask is not None: E=E[~z[mask]]
    F=np.sort(np.vstack([E[:,[0,1,2]],E[:,[0,1,3]],E[:,[0,2,3]],E[:,[1,2,3]]]),1); u,c=np.unique(F,axis=0,return_counts=True); u=u[c==1]
    m=pv.PolyData(X.astype(float),np.c_[np.full(len(u),3),u].ravel()); m['MPa']=z[key]; m=m.clean().compute_normals(auto_orient_normals=True,split_vertices=True,feature_angle=35)
    p=pv.Plotter(off_screen=True,window_size=(1200,1100)); p.set_background('white')
    p.add_mesh(m,scalars='MPa',cmap='viridis',clim=cl,smooth_shading=False,ambient=.35,scalar_bar_args=dict(title=ttl,color='black',vertical=True,position_x=.86,position_y=.2,height=.6,label_font_size=22,title_font_size=22)); p.camera_position=[pos,(300,470,440),(0,0,1)]; p.camera.zoom(1.05); p.screenshot(fn); p.close()
go('rotor_plot.npz','s',(0,80),'MPa',(-250,1350,900),H0+'/img/stress_spider.png')
go('tub.npz','amp',(0,10),'MPa',(-350,1550,1000),H0+'/img/stress_tub.png','lab')
