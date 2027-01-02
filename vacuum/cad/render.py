import pyvista as pv, json, sys
pv.OFF_SCREEN=True
O=sys.argv[1]; J=json.load(open(O+'/parts.json'))['parts']
def cut(m,c):
    try: return m.clip_closed_surface(normal=c[0],origin=c[1])
    except Exception: return m.clip(normal=c[0],origin=c[1],invert=False)
def draw(f,cam,up=(0,0,1),clip=None,only=None,skip=(),zoom=1.45,size=(1300,1000),clear=('cup','flap')):
    p=pv.Plotter(off_screen=True,window_size=size); p.set_background('white'); p.enable_anti_aliasing('ssaa')
    for r in J:
        if (only and r['grp'] not in only) or r['name'] in skip: continue
        m=pv.read(f"{O}/parts/{r['name']}.stl")
        if clip and r['name'] not in ('impeller','rotor'): m=cut(m,clip)
        if m.n_points==0: continue
        p.add_mesh(m,color=r['vis'],opacity=.35 if r['name'] in clear and not clip else 1,specular=.4,smooth_shading=False)
    p.camera_position=[cam[0],cam[1],up]; p.reset_camera(); p.camera.zoom(zoom); p.screenshot(O+'/'+f)
H=['본체','먼지통','필터','모터','손잡이','전장','배터리']
draw('hand_iso.png',((420,-480,330),(-25,0,40)),only=H)
draw('hand_back.png',((-480,420,330),(-25,0,40)),only=H)
draw('hand_cut.png',((-25,-900,40),(-25,0,40)),clip=((0,1,0),(0,0.3,0)),only=H,zoom=1.5)
draw('head_iso.png',((1250,-420,-60),(905,0,-20)),only=['바닥헤드'],zoom=1.5)
draw('full.png',((900,-1900,900),(380,0,20)),zoom=1.5,size=(1500,900))
# 옆모습 넷 (법률·디자인): 눈높이에서 나란히 보는 그림
def sides(f):
    p=pv.Plotter(off_screen=True,shape=(2,2),window_size=(2200,1700),border=False)
    for k,(t,cam,up) in enumerate((('오른쪽 (+y)',(20,900,40),(0,0,1)),('왼쪽 (-y)',(20,-900,40),(0,0,1)),('위',(20,0,900),(0,1,0)),('오른쪽 앞 비스듬히',(520,560,260),(0,0,1)))):
        p.subplot(k//2,k%2); p.set_background('white')
        for r in J:
            if r['grp'] in H: p.add_mesh(pv.read(f"{O}/parts/{r['name']}.stl"),color=r['vis'],opacity=.35 if r['name'] in('cup','flap') else 1,specular=.3)
        p.camera_position=[cam,(-20,0,40),up]; p.enable_parallel_projection(); p.reset_camera(); p.camera.zoom(1.35)
    p.screenshot(O+'/'+f)
sides('sides.png')
from PIL import Image
a,b=(Image.open(O+'/'+f).convert('RGB') for f in('hand_iso.png','hand_cut.png')); w=Image.new('RGB',(a.width+b.width,max(a.height,b.height)),'white'); w.paste(a,(0,0)); w.paste(b,(a.width,0)); w.save(O+'/report.png')
