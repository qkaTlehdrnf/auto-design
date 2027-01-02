import cadquery as cq, occvol,pyvista as pv,json,sys,numpy as np,os
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); pv.OFF_SCREEN=True
def mesh(n,tol=.35):
    s=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val(); v,f=s.tessellate(tol,.15)
    return pv.PolyData(np.array([p.toTuple() for p in v]),np.hstack([[3,*t] for t in f]))
M={n:mesh(n) for n in J}
def shot(fn,hide=(),only=None,cut=None,pos=(-900,-1700,1250),foc=(300,300,420),glass=()):
    p=pv.Plotter(off_screen=True,window_size=(1300,1400)); p.set_background('#F4F5F7'); p.remove_all_lights()
    for lp,li in (((-2500,-2500,2600),.62),((2600,-2200,1500),.42),((0,2600,2600),.45),((-2600,800,600),.25)): p.add_light(pv.Light(position=lp,focal_point=(300,300,420),intensity=li,light_type='scene light'))
    for n,m in M.items():
        if n in hide or (only and n not in only) or J[n]['g']=='T' and 'T' in hide: continue
        q=m.clip(normal=cut[0],origin=cut[1],invert=cut[2]) if cut and n not in cut[3] else m
        if q.n_points==0: continue
        o=.25 if n in glass else 1
        p.add_mesh(q,color=J[n]['color'],opacity=o,smooth_shading=True,split_sharp_edges=True,specular=.15,ambient=.28,diffuse=.8)
    p.camera_position=[pos,foc,(0,0,1)]; p.camera.zoom(1.0); p.enable_anti_aliasing('ssaa'); p.screenshot(fn); p.close()
if __name__=='__main__':
  os.makedirs(H0+'/img',exist_ok=True)
  shot(H0+'/img/front.png',hide=('T',))
  shot(H0+'/img/inside.png',hide=('side_panel_L','top_panel','front_panel','T'),pos=(-1500,-900,1100))
  shot(H0+'/img/section.png',cut=((1,0,0),(300,0,0),False,('shaft',)),pos=(-2000,300,500),hide=('T',))
  shot(H0+'/img/back.png',hide=('side_panel_R','rear_panel','top_panel','rail_rear','T'),pos=(1500,1900,1000))
