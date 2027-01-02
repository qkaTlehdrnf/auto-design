import sys
MODE,OUT,VW,w_,h_,spp=sys.argv[1],sys.argv[2],sys.argv[3],*sys.argv[4:7]
import bpy,math,os
from mathutils import Vector,Matrix
S=open('/mnt/project-files/dryer24/design/render_d2.py',encoding='utf-8').read(); S=S[:S.index("BLACK = job.endswith")]
P='/mnt/project-files/dryer24/hp10/out/parts'; sys.argv=['x',P,P,'free',OUT,w_,h_,spp]; exec(S); BLACK=False
WHT=mat('body','#ECEAE4',.4,0,.18,bevel=.5);INK=mat('ink','#1C1D20',.42,0,.2,bevel=.5);MET=mat('met','#B9B2A8',.2,1,bevel=.4);RED=mat('red','#C8402F',.45);RB=mat('rb','#151516',.7);BLK=mat('blk','#08090B',.04,ior=1.52)
BLU=mat('blu','#4a78b5',.5);SIL=mat('sil','#C4C9CF',.3,1);GR=mat('gry','#8d949e',.5);GRD=mat('grd','#54585E',.5)
CUP0=mat('c0','#BCD7EA',.08,trans=.95,ior=1.3);CUP1=mat('c1','#BFC3C7',.08,trans=.95,ior=1.3);BR=mat('br','#33363B',.9)
new=MODE in('d1','d2','v10')
M={'head':WHT,'chassis':WHT,'fh_cover':WHT,'fh_base':GR if not new else INK,'wand_tube':SIL if not new else MET,'shroud_core':GR if not new else GRD,'shroud_mesh':ST if 'ST' in globals() else SIL,'cone_pack':BLU if not new else GRD,'vf_plate':BLU if not new else GRD,'hepa':WHT,'top_cap':INK,'rear_L':INK,'rear_R':INK,'batt_case':INK,'batt_front':INK,'wire_belt':INK if not new else MET,'ui_window':BLK,'terminal':RB,'wand_upper':INK,'wand_lower':INK,'fh_collar':INK,'fh_yoke':INK,'fh_spigot':INK,'fh_wheel_L':RB,'fh_wheel_R':RB,'fh_hose':RB,'fh_pivot_L':SIL,'fh_pivot_R':SIL,'wand_wire':RB,'wand_contact':RB,'socket_contact':RB,'fh_core':INK,'flap':CUP1 if new else CUP0,'cup':CUP1 if new else CUP0,'cup_seal':RB,'flap_seal':RB}
for n in('filter_drawer','trigger','batt_latch','cup_latch','wand_latch','fh_endcap'): M[n]=RED if not new else (INK if n in('filter_drawer','fh_endcap') else MET)
M['fh_bristle']=RED if not new else BR
if MODE=='v10':
    del M['ui_window']; M.update(neck=WHT,neck_strip=BLK,bridge=INK,led_pipe=CUP1,mode_button=MET,bristle2=BR)
before=set(bpy.data.objects)
for n,m in M.items():
    f=f'/root/work/vac/stl10/{n}.stl' if MODE=='v10' else f'/root/work/vac/{MODE}/{n}.stl' if new and os.path.exists(f'/root/work/vac/{MODE}/{n}.stl') else f'/root/work/vac/stl/{n}.stl'
    imp(f,m)
if MODE in('d1','d2'):
    imp(f'/root/work/vac/{MODE}/neck.stl',WHT)
    for a_,b_ in((('cap_ring',MET),('cap_disc',BLK)) if MODE=='d1' else (('lid',BLK),('bridge',BLK),('strip',BLK))): imp(f'/root/work/vac/{MODE}/{a_}.stl',b_)
O=[o for o in bpy.data.objects if o not in before]
bpy.context.view_layer.update()
def tr(T):
    for o in O: o.matrix_world=T@o.matrix_world
bpy.ops.mesh.primitive_plane_add(size=40); fl=bpy.context.object; fl.data.materials.append(mat('floor','#D9D6D0',.6))
def area(loc,at,e,s):
    L=bpy.data.lights.new('a','AREA');L.energy=e;L.size=s;o=bpy.data.objects.new('a',L);o.location=loc;sc.collection.objects.link(o);o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.93,.95,1,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.55
if VW=='hand':
    tr(Matrix.Translation((0,0,.30))); fl.location.z=.0
    area((.9,-1.3,1.5),(0,0,.35),26,.9);area((-1.2,-.8,.9),(0,0,.35),9,1.2)
    cam((.72,-.98,.80),(.005,0,.345),92)
elif VW.startswith('o_'):
    for o in O:
        if o.name.startswith(('wand','fh_')): o.hide_render=True
    tr(Matrix.Translation((0.016,0,-.0455))); fl.hide_render=True; sc.render.film_transparent=False
    d={'front':(1,0,0),'rear':(-1,0,0),'left':(0,-1,0),'right':(0,1,0),'top':(0,0,1),'bottom':(0,0,-1)}[VW[2:]]
    c=bpy.data.cameras.new('o');c.type='ORTHO';c.ortho_scale=.32;co=bpy.data.objects.new('o',c);sc.collection.objects.link(co);sc.camera=co;v=Vector(d);co.location=v*1.5
    co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler() if d[2]==0 else ((0,0,0) if d[2]>0 else (math.pi,0,0))
    wd.node_tree.nodes['Background'].inputs[1].default_value=.9
    area(tuple(v*1.4+Vector((.5,-.5,.7))),(0,0,0),14,.8)
elif VW=='back':
    tr(Matrix.Translation((0,0,.30))); area((-.9,1.3,1.5),(0,0,.35),26,.9);area((-1.2,-.8,.9),(0,0,.35),12,1.2)
    cam((-.72,.98,.68),(-.03,0,.345),78)
else:
    a=math.radians(40); T=Matrix.Rotation(a,4,'Y'); 
    T=T if (T@Vector((.643,0,-.766))).z<-.99 else Matrix.Rotation(-a,4,'Y'); tr(T); bpy.context.view_layer.update()
    z=min((o.matrix_world@Vector(c)).z for o in O for c in o.bound_box); b=min((o.matrix_world@v.co).z for o in O for v in o.data.vertices); tr(Matrix.Translation((0,0,-b))); print('낮은 점',z,b)
    area((1.5,-2.,2.3),(.3,0,.3),62,1.4);area((-1.5,-1.6,1.4),(.3,0,.3),25,1.5)
    cam((1.25,-2.3,.95),(.42,0,.33),78)
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
