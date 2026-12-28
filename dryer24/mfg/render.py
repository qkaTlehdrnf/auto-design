import pyvista as pv,json,numpy as np,sys
O='/tmp/hp2/hp2/out/parts/';P=json.load(open('/tmp/hp2/hp2/out/parts.json')); big={'evaporator','condenser'}
C={'M1':'#c9ced6','M2':'#9db4c0','M3':'#7fa38a','M4':'#d9c79a','M5':'#8fb6d9','M6':'#c9ced6','M7':'#b59ac2'}
def rd(n): return pv.read(O+n+'.stl')
def T(m,dx=0,dy=0,dz=0): return m.translate((dx,dy,dz),inplace=False)
def plot(fn,parts,jigs,cam,size=(1500,950)):
    p=pv.Plotter(off_screen=True,window_size=size); p.set_background('white')
    for n,off,op in parts:
        m=rd(n); 
        if n=='drum_lifters_x3': m=m.rotate_y(60,point=(300,0,530),inplace=False)
        p.add_mesh(T(m,*off),color=C[P[n]['module']],opacity=op,smooth_shading=False)
    for n,off,c in jigs: p.add_mesh(T(pv.read(f'cad/{n}.stl'),*off),color=c)
    p.camera_position=cam; p.enable_anti_aliasing('ssaa'); p.screenshot(fn); print(fn)
st=lambda *s:[n for n in P if P[n]['step'] in s]
le=lambda k,ex=():[n for n in P if P[n]['step']<=k and n not in ex]
OR,DK,BL='#e07b2a','#4a4f57','#2f6fb0'
w=sys.argv[1]
if w=='1':  # 드럼 넣기 직전
    d=-560
    parts=[(n,(0,0,0),.18 if n=='side_panel_R' else 1) for n in le(15) if n not in('evaporator','condenser')]+[(n,(0,d,0),.45 if n=='drum_shell' else 1) for n in st(16)]+[(n,(0,d-430,0),1) for n in st(19,19.1)]
    j=[('J1_beam',(0,d,0),OR),('J1_heads_open',(0,d,0),OR),('J1_carriage',(0,d-430,0),BL),('J1_cart',(0,d,0),DK),('J1_rail',(0,d+0,0),DK),('J2_pallet',(0,0,0),BL),('J2_turntable',(0,0,0),DK)]
    plot('img1.png',parts,j,[(3000,-2700,1500),(300,-420,120),(0,0,1)])
elif w=='2': # 접은 머리로 빼기 직전 단면 느낌
    parts=[(n,(0,0,0),.12 if n in('side_panel_R','side_panel_L') else (.25 if n=='drum_shell' else 1)) for n in le(19.1) if n not in('evaporator','condenser','tank_housing')]
    plot('img2.png',parts,[('J1_beam',(0,0,0),OR),('J1_heads_open',(0,0,0),OR),('J1_carriage',(0,0,0),BL),('J2_pallet',(0,0,0),BL)],[(2000,-1500,1150),(300,150,420),(0,0,1)])
else:
    M=st(1.7,1.8,2,3,4,4.5,5,10)
    parts=[(n,(0,0,0),1) for n in le(1.4)]+[(n,(0,0,330),1) for n in M if n not in big]
    plot('img3.png',parts,[(k,(0,0,330),OR) for k in('J3_frame','J3_hooks_left','J3_hooks_right','J3_spine_arm')]+[('J2_pallet',(0,0,0),BL),('J2_pins',(0,0,0),BL),('J2_turntable',(0,0,0),DK)],[(1900,-1500,1250),(300,280,330),(0,0,1)])
