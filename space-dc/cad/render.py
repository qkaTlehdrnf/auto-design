import pyvista as pv,sys,numpy as np
from build import asm
pv.start_xvfb() if hasattr(pv,'start_xvfb') and False else None
def mesh(s):
    import cadquery as cq
    sh=s.val() if s.size()==1 else cq.Compound.makeCompound(s.vals()); v,t=sh.tessellate(4,.2)
    return pv.PolyData(np.array([(a.x,a.y,a.z) for a in v])/1e3,np.hstack([(3,*q) for q in t]))
def shot(fn,dep,pos,foc,up,skip=(),clip=(),size=(1800,1200),va=30,bg=('#05070d','#141c2c')):
    Q,_=asm(dep); p=pv.Plotter(off_screen=True,window_size=size); p.set_background(bg[0],top=bg[1])
    for n,s,c in Q:
        if any(k in n for k in skip): continue
        M=mesh(s)
        if any(k in n for k in clip): M=M.clip('y',origin=(0,0,0),invert=True)
        if M.n_cells==0: continue
        r=c.toTuple(); p.add_mesh(M,color=r[:3],smooth_shading=False,specular=.25,ambient=.28,diffuse=.8)
        if 'blanket' in n or 'radiator_panel' in n: p.add_mesh(M.extract_feature_edges(40),color='#6f86b8' if 'bl' in n else '#8a93a0',line_width=1)
    p.camera_position=[pos,foc,up]; p.camera.view_angle=va; p.enable_anti_aliasing('ssaa'); p.screenshot(fn); p.close()
{'dep':lambda:shot('render_deployed.png',1,(46,-46,24),(-2.5,0,0),(0,0,1),va=43),
 'back':lambda:shot('render_back.png',1,(-46,36,22),(-3,0,0),(0,0,1),va=44),
 'stow':lambda:shot('render_stowed.png',0,(-1,-19,11),(-4,0,0),(-1,0,0),va=27,size=(1200,1600)),
 'cut':lambda:shot('render_cutaway.png',1,(-7,10.5,4.5),(-3.7,0,0),(0,0,1),skip=('radiator','ram_edge','rotary_joint','joint_shield','root_link','array','blanket','hall','rcs'),clip=('bus_','adapter','compute_vessel','dome','deck','vessel_cone','cradle'),va=36)}[sys.argv[1]]()
