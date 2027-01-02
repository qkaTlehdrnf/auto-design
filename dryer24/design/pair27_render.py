S0=open('/root/work/pair/pair.py',encoding='utf-8').read()
import sys
MODE,DZN,OUT=sys.argv[1],float(sys.argv[2]),sys.argv[3]
sys.argv=['x','now','0',OUT]+sys.argv[4:7]
exec(S0[:S0.index("def dry():")])
Q='/root/work/pair/d27'
Q='/root/work/pair/d27'; U='/root/work/pair/w27'; E5='/root/work/pair/d540'
def door2(E):
    imp(f'{E}/door_ring.stl',DK); imp(f'{E}/door_trim.stl',CHk)
    for f in('hinge_barrel_1','hinge_barrel_2','finger_guard'): imp(f'{E}/{f}.stl',B)
    n=set(bpy.data.objects); lens(0)
    for o in bpy.data.objects:
        if o not in n: kk=507.4/451; o.scale.x*=kk; o.scale.z*=kk; o.location=(o.location.x*kk+.343-.3*kk,o.location.y,o.location.z*kk+.53-.53*kk)
def ctl(F):
    imp(f'{F}/band_control_homelip.stl',BD) or imp(f'{F}/band_control.stl',BD); imp(f'{F}/band_drawer.stl',BD) or imp(f'{F}/drawer_front.stl',BD)
    imp(f'{F}/knob_seat.stl',DK); imp(f'{F}/knob.stl',CHk); imp(f'{F}/button_start.stl',CHk)
    for f in('button_power','button_opt_1','button_opt_2','button_opt_3'): imp(f'{F}/{f}.stl',GB)
TK=mat('tk','#7E8488',.35)
def dryer27():
    for f in('front_panel','top_panel','side_panel_L','side_panel_R','kick_flap','control_skin','drawer_skin'): imp(f'{Q}/{f}.stl',B)
    imp(f'{Q}/water_tank.stl',TK); imp(f'{E5}/blank_cover.stl',B); imp(f'{E5}/door_bowl.stl',mat('bowl','#D9E2E6',.06,trans=.97,ior=1.49)); ctl(Q); door2(E5)
    imp(f'{Q}/drum_shell.stl',ST); imp(f'{Q}/drum_rear_head.stl',ST); imp(f'{Q}/drum_lifters_x3.stl',PP)
    for i in range(1,5): imp(f'{Q}/leveling_foot_{i}.stl',RB)
def washer27():
    for f in('front_panel','top_panel','side_panel_L','side_panel_R','kick_flap','front_strip','kick_latch_1','kick_latch_2'): imp(f'{U}/{f}.stl',B)
    ctl(U); door2(U); imp(f'{U}/drawer.stl',TK); imp(f'{U}/door_lock.stl',DK); imp(f'{U}/drum_shell.stl',ST); imp(f'{U}/drum_back.stl',ST)
    for i in(1,2,3): imp(f'{U}/lifter_{i}.stl',PP)
    imp(f'{U}/door_gasket.stl',mat('gk','#6E7378',.7))
    for i in range(1,5): imp(f'{U}/foot_{i}.stl',RB)
def ui2():
    WH=mat('wh','#FFF6E8',.5,em=1.5); text(TX,454,-3.2,810,45,WH,'RIGHT')
    DI=mat('di','#1b1c1e',.5); curve([(563.4,-3.8,805),(563.4,-3.8,815),(571.8,-3.8,810)],1.1,DI,True)
room2(0,False); lights(); sun()
for o in list(bpy.data.objects):
    if o.location.x>.8 and o.type=='MESH' and max(o.dimensions)<1: o.location.x+=.2
grp(dryer27); TX='1:48'; grp(ui2,43,140); X=-690
grp(washer27,X); TX='0:52'; grp(ui2,43+X,140)
if MODE=='ob': cam((-1.5,-3.3,1.5),(0,0,.5),62)
else: cam((.0,-4.3,1.2),(-.01,0,.53),78)
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
