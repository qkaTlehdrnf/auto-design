import cadquery as cq,pyvista as pv,json,sys,numpy as np,os
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); pv.OFF_SCREEN=True
def mesh(n,tol=.4):
    s=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val(); v,f=s.tessellate(tol,.15)
    return pv.PolyData(np.array([p.toTuple() for p in v]),np.hstack([[3,*t] for t in f]))
M={n:mesh(n) for n in J}
def shot(fn,hide=(),cut=None,pos=(-1050,-2000,1450),foc=(343,350,480)):
    p=pv.Plotter(off_screen=True,window_size=(1200,1300)); p.set_background('#E9EBEE')
    for n,m in M.items():
        if n in hide or J[n]['g']=='T': continue
        q=m.clip(normal=cut[0],origin=cut[1],invert=cut[2]) if cut and n not in cut[3] else m
        if q.n_points==0: continue
        p.add_mesh(q,color=J[n]['color'],smooth_shading=True,split_sharp_edges=True,specular=.25)
    p.camera_position=[pos,foc,(0,0,1)]; p.camera.zoom(1.25); p.enable_anti_aliasing('ssaa'); p.screenshot(fn); p.close()
K=dict(front=dict(),inside=dict(hide=("side_panel_L","top_panel","front_panel","rear_panel"),pos=(-1750,-1000,1250)),section=dict(cut=((1,0,0),(343,0,0),False,('shaft',)),pos=(-2300,380,560)),back=dict(hide=('side_panel_R','rear_panel','top_panel'),pos=(1800,2300,1150)))
for k in sys.argv[1:] or K: shot(f'{H0}/img/{k}.png',**K[k])
