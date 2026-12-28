import bpy,sys,os,math,json,glob
from mathutils import Vector
job,out,W,H,SPP=sys.argv[-5],sys.argv[-4],int(sys.argv[-3]),int(sys.argv[-2]),int(sys.argv[-1])
O=os.path.expanduser('~/work/stl/');N=os.path.expanduser('~/work/new/')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.max_bounces=6
c.use_denoising=True
try:c.denoiser='OPENIMAGEDENOISE'
except Exception as e:print('nodn',e);c.use_denoising=False
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','4'))
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
sc.view_settings.view_transform='AgX' 
def lin(h):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in(0,2,4)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in v]+[1]
def mat(name,col,rough=.5,metal=0,bump=0,trans=0,em=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if trans:b.inputs['Transmission Weight'].default_value=trans
    if em:b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=em
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1800;tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
        bn=nt.nodes.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=.0003;nt.links.new(n.outputs['Fac'],bn.inputs['Height']);nt.links.new(bn.outputs['Normal'],b.inputs['Normal'])
    return m
K=.001
def imp(path,m,off=(0,0,0),rot=None,smooth=True):
    bpy.ops.wm.stl_import(filepath=path,global_scale=K);o=bpy.context.selected_objects[0]
    if rot:
        a,px,py=rot;from mathutils import Matrix;q=1/o.scale[0]
        o.data.transform(Matrix.Translation((px*K*q,py*K*q,0))@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation((-px*K*q,-py*K*q,0)))
    o.location=[v*K for v in off];o.data.materials.append(m)
    if smooth:
        bpy.context.view_layer.objects.active=o;bpy.ops.object.shade_smooth_by_angle(angle=math.radians(28))
    return o
FONT=bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Medium.otf')
KFONT=bpy.data.fonts.load(os.path.expanduser('~/work/KR.otf'))
def text(s,x,y,z,size,m,off,al='CENTER',ko=False):
    cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.size=size*K;cu.align_x=al;cu.align_y='CENTER';cu.font=KFONT if ko and KFONT else FONT
    o=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=((x+off[0])*K,(y+off[1])*K,(z+off[2])*K);cu.materials.append(m)
def curve(pts,w,m,off,cyc=False):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=w/2*K;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=((q[0]+off[0])*K,(q[1]+off[1])*K,(q[2]+off[2])*K,1)
    sp.use_cyclic_u=cyc;o=bpy.data.objects.new('c',cu);bpy.context.collection.objects.link(o);cu.materials.append(m)
def arc(x,z,r,a0,a1,y,n=40):return[(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)),y,z+r*math.sin(math.radians(a0+(a1-a0)*i/n)))for i in range(n+1)]
C={'white':('#ECEAE4','#26282B'),'allwhite':('#ECEAE4','#E6E4DE'),'sage':('#9DA893','#2B2E2B'),'greige':('#CFC5B6','#34302C')}
inner=None
def common():
    return dict(steel=mat('st','#B8BCC0',.28,1),dark=mat('dk','#111214',.6),pp=mat('pp','#C9C6BF',.5),felt=mat('f','#6b6a60',.9),rub=mat('r','#1b1b1c',.7),glass=mat('gl','#0B0C0E',.12))
M=common()
def dryer(new,col,off=(0,0,0),door=0,tank=0,lamp=False):
    body,dc=C[col];B=mat('b'+col,body,.42,0,.35);D=mat('d'+col,dc,.5 if new else .22,0,.3 if new else 0);A=mat('a'+col,body,.5,0,.15)
    S=N if new else O;L=lambda n,m,**k:imp((S if os.path.exists(S+n+'.stl') else O)+n+'.stl',m,off=k.pop('o',off),**k)
    for n in('side_panel_L','side_panel_R','top_panel'):L(n,B)
    L('front_panel',B);L('rear_panel',B)
    L('plinth_filter_cassette',A);L('control_fascia',A if new else mat('fas','#5b6470',.45));
    for i in range(1,5):L(f'leveling_foot_{i}',M['rub'])
    for n in('front_lip_ring','drum_shell','drum_rear_head'):L(n,M['steel'])
    for n in('drum_lifters_x3','lint_housing','lint_filter'):L(n,M['pp'])
    L('front_felt_seal',M['felt']);L('front_bulkhead',M['dark'])
    L('water_tank',A if new else mat('tk','#DDE3E6',.3,0,0,.5),o=(off[0],off[1]-tank,off[2]))
    L('display_lens',M['glass'])
    hx,sg=(525,1) if new else(75,-1);r=(sg*door,hx,-12)if door else None
    L('door_outer',D,rot=r);L('door_inner_bowl',mat('bw','#A9B4BA',.35)if new else mat('bw','#CFE0EA',.1,0,0,.8),rot=r);L('door_gasket',M['rub'],rot=r)
    for i in(1,2):
        hm=D if new else M['steel'];L(f'hinge_door_leaf_{i}',hm,rot=r);L(f'hinge_frame_leaf_{i}',hm);L(f'hinge_pin_{i}',hm)
    for g in glob.glob(O+'FAST__*.stl'):
        b=os.path.basename(g)
        if new and ('hinge' in b or 'catch' in b):
            continue
        imp(g,B if new else M['steel'],off)
    if new:
        I=mat('ink'+col,'#3A3D40' if col!='sage' else '#22261f',.6);W_=mat('w','#F4F7F5',.5,em=2.2);kn=mat('kn','#2A2C2F',.45,0,.15)
        L('knob',kn)
        for n in('button_power','button_opt_1','button_opt_2','button_opt_3'):L(n,A)
        L('button_start',kn)
        text('1:48',345+45,-12.15,783,20,W_,off)
        if KFONT:text('표준',345+45,-12.15,805,11.5,W_,off,ko=True)
        # 아이콘 (선 1.1 mm): 전원, 건조 정도, 예약, 잠금, 시작
        y=-13.35
        curve(arc(246,791.5,4.4,125,415,y),.9,I,off);curve([(246,y,792),(246,y,797.4)],.9,I,off)
        for a in(0,1,2):curve([(451.5+a*4.5,y,787.5),(451.5+a*4.5,y,790.5+a*2.6)],1.5,I,off)
        curve(arc(482,791.5,4.6,0,360,y),.9,I,off,True);curve([(482,y,794.6),(482,y,791.5),(484.4,y,790)],.9,I,off)
        curve([(504.4,y,787.6),(511.6,y,787.6),(511.6,y,792.2),(504.4,y,792.2)],.9,I,off,True);curve(arc(508,792.2,2.5,0,180,y),.9,I,off)
        wi=mat('wi','#F1EFEA',.5);curve([(542.2,-13.75,785.9),(542.2,-13.75,797.1),(551.6,-13.75,791.5)],1.3,wi,off,True)
        curve([(300,-30.7,807),(300,-30.7,812)],1.4,wi,off)
    else:
        L('knob',mat('cr','#D8DADC',.08,1))
        for i in range(1,5):L(f'button_cap_{i}',mat('bc','#D0D3D6',.4))
    if lamp:
        ld=bpy.data.lights.new('l','AREA');ld.energy=1.2;ld.size=.03;ld.color=(1,.93,.82);lo=bpy.data.objects.new('l',ld);lo.location=((350+off[0])*K,(100+off[1])*K,(700+off[2])*K);lo.rotation_euler=(math.radians(35),0,0);bpy.context.collection.objects.link(lo)
def studio(w=8):
    fm=mat('fl','#A89F92',.6);wm=mat('wl','#BDB5A9',.9);sc.view_settings.exposure=.75;sc.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.mesh.primitive_plane_add(size=w*2,location=(.3,0,0));bpy.context.object.data.materials.append(fm)
    bpy.ops.mesh.primitive_plane_add(size=w*2,location=(.3,.72,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(wm)
    for loc,e,s in(((-1.8,-2.6,2.7),95,1.8),((2.8,-2.0,1.8),32,1.6),((.3,-1.0,3.4),40,2.5)):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;o=bpy.data.objects.new('a',l);o.location=loc;bpy.context.collection.objects.link(o);o.rotation_euler=(Vector((.3,.2,.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.9,.93,1,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.35
def cam(loc,tgt,lens):
    cd=bpy.data.cameras.new('c');cd.lens=lens;o=bpy.data.objects.new('c',cd);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);sc.camera=o
studio()
A34=((-.95,-2.35,1.2),(.27,.2,.42),74)
if job=='before':dryer(False,'white');cam(*A34)
elif job in('white','allwhite','sage','greige'):dryer(True,job);cam(*A34)
elif job=='open':dryer(True,'white',door=95,tank=150,lamp=True);cam((-1.15,-2.5,1.3),(.24,-.05,.44),62)
elif job=='panel':dryer(True,'white');cam((.14,-.95,1.08),(.30,0,.765),58)
elif job=='panel_before':dryer(False,'white');cam((.14,-.95,1.08),(.30,0,.765),58)
elif job=='grip':dryer(True,'white');cam((-.42,-.62,.72),(.13,-.01,.53),70)
elif job=='colors':
    for i,k in enumerate(('white','allwhite','sage')):dryer(True,k,off=(i*720-720,0,0))
    cam((.3,-4.4,1.05),(.3,0,.43),66)
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
