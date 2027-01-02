"""세탁기(왼쪽)와 건조기(오른쪽) 나란히. python pair.py <now|fix> <dz> <out> <w> <h> <spp>"""
import sys,os
V,DZ,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; WH_=sys.argv[4:7]
os.environ['SAG']='0'
S=open('/mnt/project-files/dryer24/design/render_d2.py',encoding='utf-8').read(); S=S[:S.index("BLACK = job.endswith")]
P='/mnt/project-files/dryer24/hp10/out/parts'; WP='/root/work/pair/w'
sys.argv=['x',P,P,'free',out,*WH_]; exec(S); BLACK=False
def grp(f,dx=0,dz=0,skip=()):
    a=set(bpy.data.objects); f(); new=[o for o in bpy.data.objects if o not in a]
    for o in new: o.location.x+=dx*K; o.location.z+=dz*K
    return new
def door(off_z=0,bowl=True):
    DK=mat('dk','#1C1D20',.42,0,.25,bevel=.4); CH=mat('trim','#B9B2A8',.2,1,bevel=.5,aniso=.6)
    imp(f'{P}/door_ring.stl',DK); imp(f'{P}/door_trim.stl',CH); lens(0)
    if bowl: imp(f'{P}/door_bowl.stl',mat('bowl','#D9E2E6',.06,trans=.97,ior=1.49))
def ui(dryer_=True):
    WH=mat('wh','#FFF6E8',.5,em=1.5); y=-3.2; text('1:48' if dryer_ else '0:52',454,y,810,45,WH,'RIGHT')
    DI=mat('di','#1b1c1e',.5); curve([(563.4,-3.8,805),(563.4,-3.8,815),(571.8,-3.8,810)],1.1,DI,True); curve([(300,-22.5,826),(300,-22.5,831)],1.3,DI)
B=mat('body','#ECEAE4',.4,0,.18,bevel=.6); BD=mat('bnd','#08090B',.04,ior=1.52,bevel=.4); CHk=mat('trk','#B9B2A8',.2,1,bevel=.5); GB=mat('gb','#090A0C',.04,ior=1.52,bevel=.4); DK=mat('dk0','#1C1D20',.42); RB=mat('rb','#151516',.7); ST=mat('st','#C4C6C8',.24,1); GR=mat('gr','#8D9298',.5); PP=mat('pp','#D5D2CB',.45)
def controls():
    imp(f'{P}/band_control_homelip.stl',BD); imp(f'{P}/band_drawer.stl',BD); imp(f'{P}/knob_seat.stl',DK); imp(f'{P}/knob.stl',CHk); imp(f'{P}/button_start.stl',CHk)
    for f in('button_power','button_opt_1','button_opt_2','button_opt_3'): imp(f'{P}/{f}.stl',GB)
def dry():
    for f in('front_panel','top_panel','side_panel_L','side_panel_R','kick_flap','control_skin','finger_guard','blank_cover','water_tank','hinge_barrel_1','hinge_barrel_2'): imp(f'{P}/{f}.stl',B)
    controls(); door(); ui()
    for f in('drum_shell','drum_rear_head'): imp(f'{P}/{f}.stl',ST)
    imp(f'{P}/drum_lifters_x3.stl',PP); imp(f'{P}/front_bulkhead.stl',RB)
    for i in range(1,5): imp(f'{P}/leveling_foot_{i}.stl',RB)
def drumw():
    for f in('drum_shell','drum_back'): imp(f'{WP}/{f}.stl',ST)
    for i in(1,2,3): imp(f'{WP}/lifter_{i}.stl',PP)
    imp(f'{WP}/door_gasket.stl',mat('gk','#6E7378',.7))
def was_now():
    for f in('front_panel','top_panel','side_panel_L','side_panel_R','kick_plate','filter_door'): imp(f'{WP}/{f}.stl',B)
    for f in('band_control','drawer_front'): imp(f'{WP}/{f}.stl',BD)
    imp(f'{WP}/door_ring.stl',DK); imp(f'{WP}/door_lens.stl',GB); imp(f'{WP}/rail_front.stl',GR); imp(f'{WP}/door_hinge.stl',GR); imp(f'{WP}/door_hook.stl',ST); imp(f'{WP}/door_lock.stl',DK); imp(f'{WP}/ui_carrier.stl',DK)
    for i in range(1,5): imp(f'{WP}/foot_{i}.stl',RB)
def was_fix():
    # 겉은 건조기 부품 그대로 (띠, 서랍 앞, 다이얼, 단추, 아래 여닫이 판), 문만 아래로
    for f in('top_panel','side_panel_L','side_panel_R'): imp(f'{P}/{f}.stl',B)
    rbox(.0005,.5995,-.003,.012,.020,.1614,B,.001); o=rbox(.0005,.5995,-.003,.012,.1626,.7763,B,.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=.196,depth=.1,location=(.3,0,.44+DZ*K),rotation=(math.pi/2,0,0),vertices=192); h=bpy.context.object; m=o.modifiers.new('c','BOOLEAN'); m.object=h; m.operation='DIFFERENCE'; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(h)
    controls(); ui(False)
    for i in range(1,5): imp(f'{P}/leveling_foot_{i}.stl',RB)
W2='/root/work/pair/w2'
def was_v2():
    for f in('front_panel','top_panel','side_panel_L','side_panel_R','kick_plate','finger_guard_ground','hinge_barrel_1_snap','hinge_barrel_2_snap'): imp(f'{W2}/{f}.stl',B)
    for f in('band_control','drawer_front'): imp(f'{W2}/{f}.stl',BD)
    for f in('drawer_handle','knob_seat','door_lock','door_ring'): imp(f'{W2}/{f}.stl',DK)
    for f in('knob','button_start','door_trim'): imp(f'{W2}/{f}.stl',CHk)
    for f in('button_power','button_opt_1','button_opt_2','button_opt_3'): imp(f'{W2}/{f}.stl',GB)
    for f in('hinge_fixed','hinge_door'): imp(f'{W2}/{f}.stl',ST)
    for f in('drum_shell','drum_back'): imp(f'{W2}/{f}.stl',ST)
    for i in(1,2,3): imp(f'{W2}/lifter_{i}.stl',PP)
    imp(f'{W2}/door_gasket.stl',mat('gk','#6E7378',.7)); ui(False)
    for i in range(1,5): imp(f'{W2}/foot_{i}.stl',RB)
room2(0,False); lights(); sun()
for o in list(bpy.data.objects):        # 탁자와 수건을 오른쪽으로 조금
    if o.location.x>.8 and o.type=='MESH' and max(o.dimensions)<1: o.location.x+=.1
grp(dry)
X=-604
if V=='v2':
    a0=set(bpy.data.objects); grp(was_v2,X); grp(lambda:lens(0),X,-90)
elif V=='now': grp(was_now,X)
else: grp(was_fix,X); grp(lambda:door(bowl=False),X,DZ-90); grp(drumw,X,DZ)
cam((.10,-4.3,1.12),(.02,0,.47),72)
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
