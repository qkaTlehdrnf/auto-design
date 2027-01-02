"""D2 사실적 렌더링 (Blender Cycles). 실행: python render_d2.py <D2 STL 폴더> <hp2 STL 폴더> <장면> <출력> <가로> <세로> <샘플>
장면: hero, front, control, edge, open, free(단독), stack(세탁기 위, 세탁기는 그림용 임시 모양), hero_ink(위 덧판도 먹색 유리)"""
import bpy, sys, os, math, glob, random
from mathutils import Vector, Matrix
DN, DO, job, out = sys.argv[1:5]; W, H, SPP = map(int, sys.argv[5:8]); K = .001
FONT = os.path.expanduser('~/work/KR.otf')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles
c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.max_bounces = 10; c.transmission_bounces = 8; c.use_denoising = True; c.sample_clamp_indirect = 6
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('TH', '4'))
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
def lin(h):
    v = [int(h.lstrip('#')[i:i+2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v] + [1]
def mat(name, col, rough=.5, metal=0, bump=0, scale=1800, trans=0, em=0, coat=0, bevel=0, aniso=0, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = lin(col); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior
    I['Transmission Weight'].default_value = trans; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .04; I['Anisotropic'].default_value = aniso
    if em: I['Emission Color'].default_value = lin(col); I['Emission Strength'].default_value = em
    last = None
    if bevel:
        bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = bevel * K; last = bv.outputs['Normal']; nt.links.new(last, I['Normal'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], n.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = .0002; nt.links.new(n.outputs['Fac'], bn.inputs['Height'])
        if last: nt.links.new(last, bn.inputs['Normal'])
        nt.links.new(bn.outputs['Normal'], I['Normal'])
    return m
def imp(path, m, dy=0, rot=0, piv=(525, -22), flap=False):
    if not os.path.exists(path): return None
    bpy.ops.wm.stl_import(filepath=path, global_scale=K); o = bpy.context.selected_objects[0]
    bpy.ops.object.transform_apply(scale=True, location=True, rotation=True)
    if rot: o.data.transform(Matrix.Translation((piv[0]*K, piv[1]*K, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation((-piv[0]*K, -piv[1]*K, 0)))
    if dy: o.data.transform(Matrix.Translation((0, dy*K, 0)))
    o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(25)); return o
def rbox(x0, x1, y0, y1, z0, z1, m, r=.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object; o.scale = (x1-x0, y1-y0, z1-z0); bpy.ops.object.transform_apply(scale=True)
    if r: b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 4; bpy.ops.object.shade_smooth_by_angle(angle=.6)
    o.data.materials.append(m); return o
KF = bpy.data.fonts.load(FONT)
def text(s, x, y, z, size, m, al='CENTER'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size*K; cu.align_x = al; cu.align_y = 'CENTER'; cu.font = KF
    o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); o.rotation_euler = (math.pi/2, 0, 0); o.location = (x*K, y*K, z*K); cu.materials.append(m)
def curve(pts, w, m, cyc=False):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w/2*K; sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p, q in zip(sp.points, pts): p.co = (q[0]*K, q[1]*K, q[2]*K, 1)
    sp.use_cyclic_u = cyc; o = bpy.data.objects.new('c', cu); sc.collection.objects.link(o); o.scale = (1, .12, 1); o.location.y = pts[0][1]*K*.88; cu.materials.append(m)
arc = lambda x, z, r, a0, a1, y, n=48: [(x + r*math.cos(math.radians(a0+(a1-a0)*i/n)), y, z + r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def glass_mat():
    """가운데는 짙게 비치고 r 165~185 mm 부터 뒤에서 검게 인쇄된 유리"""
    m = bpy.data.materials.new('glass'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    o = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); a = N.new('ShaderNodeBsdfPrincipled'); g = N.new('ShaderNodeMixShader'); t = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy'); fr = N.new('ShaderNodeFresnel')
    a.inputs['Base Color'].default_value = lin('#08090B'); a.inputs['Roughness'].default_value = .035; a.inputs['IOR'].default_value = 1.52
    t.inputs[0].default_value = (.26, .265, .28, 1); gl.inputs['Roughness'].default_value = .02; fr.inputs[0].default_value = 1.52
    L.new(fr.outputs[0], g.inputs[0]); L.new(t.outputs[0], g.inputs[1]); L.new(gl.outputs[0], g.inputs[2])
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rad'; mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 150; mr.inputs['From Max'].default_value = 186
    L.new(at.outputs['Fac'], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(g.outputs[0], mx.inputs[1]); L.new(a.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
SAG = float(os.environ.get('SAG', 6))          # 돔 높이 mm (0 = 평면 유리)
def lens(rot):
    """유리는 STL 삼각형이 길어 반사가 울퉁불퉁하므로 같은 식으로 고운 회전면을 새로 만든다"""
    V, F, R = [], [], []; nr, na = 72, 192
    for i in range(nr+1):
        r = 226*i/nr
        for j in range(na):
            a = 2*math.pi*j/na; V.append(((300+r*math.cos(a))*K, ((-32.6 if not SAG else -32)+SAG*((r/226)**2-1))*K, (530+r*math.sin(a))*K)); R.append(r)
    for i in range(nr):
        for j in range(na): F.append((i*na+j, i*na+(j+1)%na, (i+1)*na+(j+1)%na, (i+1)*na+j))
    me = bpy.data.meshes.new('lens'); me.from_pydata(V, [], F); at = me.attributes.new('rad', 'FLOAT', 'POINT'); at.data.foreach_set('value', R)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('lens', me); sc.collection.objects.link(o); me.materials.append(glass_mat())
    if rot: me.transform(Matrix.Translation((.525, -.022, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation((-.525, .022, 0)))
def band_mat():
    """위 띠(z 777 위)만 검은 유리, 아래는 흰 몸체 색"""
    m = mat('band', '#ECEAE4', .38, bevel=.6); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']
    g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); f = N.new('ShaderNodeMath'); f.operation = 'GREATER_THAN'; f.inputs[1].default_value = .777; L.new(s.outputs[2], f.inputs[0])
    for k, u, v in (('Base Color', lin('#1D1E21' if BLACK else '#ECEAE4'), lin('#08090B')), ('Roughness', (.38,)*3+(1,), (.04,)*3+(1,))):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = u; x.inputs[7].default_value = v; L.new(f.outputs[0], x.inputs[0]); L.new(x.outputs[2], b.inputs[k])
    h = N.new('ShaderNodeMath'); h.operation = 'GREATER_THAN'; h.inputs[1].default_value = .0005; L.new(s.outputs[1], h.inputs[0])          # 손잡이 홈 안쪽은 무광
    y = N.new('ShaderNodeMix'); y.data_type = 'RGBA'; y.inputs[7].default_value = (.55,)*3+(1,); L.new(h.outputs[0], y.inputs[0]); L.new(b.inputs['Roughness'].links[0].from_socket, y.inputs[6]); L.new(y.outputs[2], b.inputs['Roughness'])
    return m
def dryer(door=0, tank=0, ink=False, lamp=9.):
    B = mat('body', '#1D1E21' if BLACK else '#ECEAE4', .4, 0, .18, bevel=.6); DK = mat('dk', '#1C1D20', .42, 0, .25, bevel=.4)
    CH = mat('trim', '#B08A66' if BLACK else '#B9B2A8', .2, 1, bevel=.5, aniso=.6); GB = mat('gb', '#090A0C', .04, 0, ior=1.52, bevel=.4)
    SK = band_mat() if ink else B; ST = mat('st', '#C4C6C8', .24, 1); RB = mat('rb', '#151516', .7); PP = mat('pp', '#D5D2CB', .45); BL = mat('blk', '#050505', .9)
    n = lambda f, m, **k: imp(f'{DN}/{f}.stl', m, **k); o = lambda f, m: imp(f'{DO}/{f}.stl', m)
    n('body', B); n('drawer', SK, dy=-tank); n('band_drawer', SK, dy=-tank); n('control_skin', SK); n('band_control', SK); n('finger_guard', B); n('blank_cover', B); n('sensor_plug', B); n('latch_plug', B); n('hinge_pin', DK, rot=door); [n(f'pin_plug_{i}', B, rot=door) for i in (1, 2)]; [n(f'hinge_washer_{i}', ST) for i in (1, 2)]; [n(f'hinge_barrel_{i}', B, rot=door) for i in (1, 2)]; n('kick_flap', B); n('hinge_fixed', B)
    n('display_lens', GB); n('knob_seat', DK); n('knob', CH)
    BT = GB if ink else B
    for f in ('button_power', 'button_opt_1', 'button_opt_2', 'button_opt_3'): n(f, BT)
    n('button_start', CH)
    for f in ('door_ring', 'hinge_door', 'latch_hook', 'door_seal_soft'):
        if os.path.exists(f'{DN}/{f}.stl'): n(f, DK, rot=door)
    n('door_trim', CH, rot=door); lens(door)
    n('door_bowl', mat('bowl', '#D9E2E6', .06, trans=.97, ior=1.49), rot=door); n('door_gasket', RB, rot=door)
    for f in ('front_lip_ring', 'drum_shell', 'drum_rear_head'): o(f, ST)
    for f in ('drum_lifters_x3', 'lint_housing', 'lint_filter'): o(f, PP)
    o('front_bulkhead', RB); o('front_felt_seal', RB); o('rear_panel', B)
    for i in range(1, 5): o(f'leveling_foot_{i}', RB)
    rbox(.152, .592, .006, .02, .74, .845, BL, 0)       # 틈 안쪽이 비치지 않게
    if lamp:
        ld = bpy.data.lights.new('l', 'AREA'); ld.energy = lamp; ld.size = .05; ld.color = (1, .86, .68); lo = bpy.data.objects.new('l', ld); lo.location = (.30, .09, .70); lo.rotation_euler = (math.radians(38), 0, 0); sc.collection.objects.link(lo)
    WH = mat('wh', '#FFF6E8', .5, em=1.5); IC = mat('ic', '#C9C6BF', .5) if ink else mat('ic', '#26282B', .5); y = -3.18
    text('1:48', 454, -3.1, 810, 45, WH, 'RIGHT')          # 글자 크기 45 = 실제 숫자 높이 24 mm (Blender 에서 재면 크기의 0.53 배)
    y0 = -3.1; sh = [(-7, 6), (-2.6, 6.5), (0, 4.6), (2.6, 6.5), (7, 6), (8, 1), (4.6, .4), (4.6, -6.5), (-4.6, -6.5), (-4.6, .4), (-8, 1)]
    curve([(359 + p, y0, 819 + q) for p, q in sh], .9, WH, True)                                          # 코스 그림 (셔츠)
    W2 = mat('wh2', '#A9A49B', .5, em=.35); curve([(352.5, y0, 807), (365.5, y0, 807), (363, y0, 796), (355, y0, 796)], .8, W2, True)
    for q in (0, 1, 2): curve([(353.6 + q * .8, y0, 804.2 - q * 2.8), (364.4 - q * .8, y0, 804.2 - q * 2.8)], .6, W2)      # 필터 청소 알림
    curve(arc(246, 810, 3.6, 125, 415, y), .7, IC); curve([(246, y, 810.6), (246, y, 815)], .7, IC)
    for a in (0, 1, 2): curve([(474.6+a*3.4, y, 807), (474.6+a*3.4, y, 809.6+a*2.2)], 1.1, IC)
    curve(arc(505, 810, 3.8, 0, 360, y), .7, IC, True); curve([(505, y, 812.5), (505, y, 810), (506.9, y, 808.8)], .7, IC)
    curve([(529, y, 806.8), (535, y, 806.8), (535, y, 810.8), (529, y, 810.8)], .7, IC, True); curve(arc(532, 810.8, 2.1, 0, 180, y), .7, IC)
    DI = mat('di', '#1b1c1e', .5); curve([(563.4, y, 805), (563.4, y, 815), (571.8, y, 810)], 1.1, DI, True); curve([(300, -21.5, 826), (300, -21.5, 831)], 1.3, DI)
def noise_col(m, c1, c2, scale, vec=(1, 1, 1), detail=6, wave=False, rough=None):
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = vec
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Distortion'].default_value = .6 if wave else 0
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].color = lin(c2)
    L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0]); L.new(n.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); return m
def towel(x, y, z, w, d, h, col, seed):
    """접은 수건: 둥근 접힘 + 천 요철"""
    m = mat('tw'+str(seed), col, .95, 0, 1., scale=900); m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .4
    for i in range(3):
        o = rbox(x, x+w, y, y+d, z+i*h/3+.0005, z+(i+1)*h/3-.0005, m, h/6.2); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 3; s.subdivision_type = 'SIMPLE'
        t = bpy.data.textures.new('t'+str(seed)+str(i), 'CLOUDS'); t.noise_scale = .09; dp = o.modifiers.new('d', 'DISPLACE'); dp.texture = t; dp.strength = .006; dp.texture_coords = 'GLOBAL'
def room():
    """세탁실: 참나무 상판과 옆장, 미장 벽, 돌 바닥, 왼쪽 큰 창"""
    wall = noise_col(mat('wall', '#CFC7BB', .9, 0, .5, scale=60), '#C5BCAF', '#D6CFC4', 2.2)
    oak = noise_col(mat('oak', '#A67C52', .45, 0, .15, scale=300), '#7E5A39', '#B48A60', 9, (.6, 7, 7), 8, True)
    floor = noise_col(mat('floor', '#8D857A', .35, 0, .15, scale=80), '#8A8278', '#979086', 5)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); bpy.context.object.data.materials.append(floor)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, .70, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(wall)
    rbox(-1.9, 1.9, -.03, .70, .868, .906, oak, .003)                     # 상판
    cab = mat('cab', '#5B5F58', .5, 0, .1, bevel=.8)
    for x0, x1 in ((.612, 1.21), (1.214, 1.9)): rbox(x0, x1, -.004, .016, .09, .860, cab, .0015); 
    rbox(.612, 1.9, .016, .69, .09, .866, cab, 0); rbox(.612, 1.9, .05, .69, 0, .09, mat('tk', '#2c2d2b', .7), 0)
    for x0, x1 in ((-.612, -.012), (-1.214, -.616)): rbox(x0, x1, -.004, .016, .09, .860, cab, .0015)
    rbox(-1.9, -.012, .016, .69, .09, .866, cab, 0); rbox(-1.9, -.012, .05, .69, 0, .09, bpy.data.materials['tk'], 0)
    towel(.36, .16, .906, .30, .34, .105, '#E4DDD0', 1); towel(.375, .175, 1.011, .27, .31, .085, '#8C9486', 2)
    cer = mat('cer', '#D9D2C5', .55, 0, .3, scale=200)                  # 도자기 병
    prof = [(0, 0), (.05, 0), (.066, .03), (.07, .08), (.055, .14), (.025, .18), (.022, .215), (.028, .225), (.022, .225), (.018, .2)]
    V = [(.05+r*math.cos(2*math.pi*j/64), .32+r*math.sin(2*math.pi*j/64), .906+z) for r, z in prof for j in range(64)]
    me = bpy.data.meshes.new('v'); me.from_pydata(V, [], [(i*64+j, i*64+(j+1) % 64, (i+1)*64+(j+1) % 64, (i+1)*64+j) for i in range(len(prof)-1) for j in range(64)])
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('v', me); sc.collection.objects.link(o); me.materials.append(cer); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
    random.seed(4); tw = mat('twig', '#6B5238', .8); lf = mat('leaf', '#66704F', .6)
    for i in range(7):                                                     # 마른 가지
        a = random.uniform(0, 6.28); sx, sy, h = .13*math.cos(a), .10*math.sin(a), random.uniform(.32, .5); P = [((.05+sx*(t/10)**1.6)*1e3, (.32+sy*(t/10)**1.6)*1e3, (1.08+h*t/10)*1e3) for t in range(11)]
        cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0012; sp = cu.splines.new('POLY'); sp.points.add(10)
        for p, q in zip(sp.points, P): p.co = (q[0]*K, q[1]*K, q[2]*K, 1)
        ob = bpy.data.objects.new('c', cu); sc.collection.objects.link(ob); cu.materials.append(tw)
        for t in range(4, 11):
            for sg in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1, location=(P[t][0]*K+sg*.012, P[t][1]*K, P[t][2]*K+.006)); l = bpy.context.object; l.scale = (.017, .0025, .007); l.rotation_euler = (random.uniform(-.6, .6), -sg*.6, random.uniform(0, 3)); l.data.materials.append(lf); bpy.ops.object.shade_smooth()
def disc(cx, y0, y1, cz, r, m, ri=0, bev=.002):
    """앞을 보는 원판이나 고리"""
    n = 128; P = [(ri, y0), (r, y0), (r, y1), (ri, y1)]; V = [(cx+q*math.cos(2*math.pi*j/n), y, cz+q*math.sin(2*math.pi*j/n)) for q, y in P for j in range(n)]
    F = [(i*n+j, i*n+(j+1) % n, ((i+1) % 4)*n+(j+1) % n, ((i+1) % 4)*n+j) for i in range(4) for j in range(n)]
    me = bpy.data.meshes.new('d'); me.from_pydata(V, [], F); o = bpy.data.objects.new('d', me); sc.collection.objects.link(o); me.materials.append(m)
    bpy.context.view_layer.objects.active = o
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = 1.
    for p in me.polygons: p.use_smooth = abs(p.normal.y) < .5
def washer(z):
    """그림용 임시 세탁기 600 x 850, 상표 없는 흔한 모양"""
    B = mat('wb', '#E9E8E4', .35, bevel=.6); D = mat('wd', '#2A2C30', .3); G = mat('wg', '#0B0C0E', .04, ior=1.52); S = mat('ws', '#C8C8C6', .25, 1)
    rbox(0, .6, 0, .60, z+.02, z+.85, B, .006); rbox(.0015, .5985, -.004, .004, z+.735, z+.846, B, .003); rbox(.02, .20, -.007, 0, z+.752, z+.83, B, .003); rbox(.40, .57, -.0065, 0, z+.765, z+.82, G, .002)
    disc(.30, -.034, -.004, z+.791, .026, S); disc(.30, -.030, .002, z+.42, .235, D, .165, .006); disc(.30, -.016, -.010, z+.42, .168, G)
    for x in (.05, .55): disc(x, .04, .09, z+.01, .018, D)
    for x in (.05, .55): rbox(x-.018, x+.018, .04, .08, z, z+.022, D, .003)
def room2(z, stack):
    """옆장 없는 방: 옆면과 바닥 틈이 다 보인다. z = 바닥 높이"""
    wall = noise_col(mat('wall', '#CFC7BB', .9, 0, .5, scale=60), '#C5BCAF', '#D6CFC4', 2.2); wood = noise_col(mat('oakf', '#A67C52', .4, 0, .1, scale=300), '#8A6644', '#B08A62', 9, (7, .5, 7), 10, True); oak = noise_col(mat('oak', '#A67C52', .45, 0, .15, scale=300), '#7E5A39', '#B48A60', 9, (.6, 7, 7), 8, True)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, z)); bpy.context.object.data.materials.append(wood)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, .74, z)); o = bpy.context.object; o.rotation_euler = (math.pi/2, 0, 0); o.data.materials.append(wall)
    rbox(-3, 3, .728, .74, z, z+.09, mat('base', '#DAD4C9', .6), .002)            # 걸레받이
    if stack: rbox(.004, .596, .03, .58, z+.85, z+.871, mat('kit', '#1C1D20', .6), .001); washer(z)       # 적층 받침
    x = .86; rbox(x, x+.44, .2, .62, z+.42, z+.45, oak, .004)
    for a in (x+.03, x+.41):
        for b in (.23, .59): rbox(a-.014, a+.014, b-.014, b+.014, z, z+.42, oak, .003)
    towel(x+.06, .25, z+.45, .32, .32, .105, '#E4DDD0', 1); towel(x+.075, .265, z+.555, .29, .29, .085, '#8C9486', 2)
def light(loc, tgt, e, sx, sy, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.energy = e; l.size = sx; l.size_y = sy; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
def lights():
    p = next(q for d in sys.path for q in glob.glob(d + '/bpy/*/datafiles/studiolights/world/interior.exr'))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p); hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .3 if job.startswith('stack') else 1; nt.links.new(e.outputs[0], hs.inputs['Color']); nt.links.new(hs.outputs[0], nt.nodes['Background'].inputs[0])      # 쌓은 높이에서는 하늘이 유리에 파랗게 비쳐 채도를 낮춤; nt.nodes['Background'].inputs[1].default_value = .35
    for i in range(2): light((-2.3, -1.9+i*.95, 1.55), (.3, .1, .55), 34, .8, 1.9, (1, .95, .88))     # 창 두 짝: 유리에 창살 모양 반사
    light((2.4, -2.6, 1.7), (.3, 0, .5), 14, 1.6, 1.6, (.86, .92, 1))
def sun():
    """창으로 비껴 드는 햇빛: 창살 모양 가림판 + 해"""
    m = mat('occ', '#777777', .9); X0, X1 = -2.62, -2.60
    rbox(X0, X1, -5, -2.75, 0, 4, m, 0); rbox(X0, X1, -.55, .7, 0, 4, m, 0); rbox(X0, X1, -2.75, -.55, 0, .8, m, 0); rbox(X0, X1, -2.75, -.55, 2.5, 4, m, 0)
    for y in (-2.02, -1.29): rbox(X0, X1, y-.03, y+.03, .8, 2.5, m, 0)
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 5.5; l.angle = math.radians(1.2); l.color = (1, .87, .7); o = bpy.data.objects.new('s', l); o.rotation_euler = Vector((2.9, 1.75, -.85)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
def cam(loc, tgt, lens, f=0, focus=None):
    cd = bpy.data.cameras.new('c'); cd.lens = lens; o = bpy.data.objects.new('c', cd); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o
    if f: cd.dof.use_dof = True; cd.dof.aperture_fstop = f; cd.dof.focus_distance = (Vector(focus or tgt)-Vector(loc)).length
def safety_label(kind):
    """화재(E50)·누설(E31) 안내와 설명서 기호. kind kr: 검은 띠의 빈자리, us: 흰 앞면 오른쪽 위 모서리. 문구는 service/codes/door_label.csv.
    번호 높이 10, 본문 5 (북미 6.4), 기호 15 mm 이상. 설명서 기호는 자리 그림이며 양산은 ISO 7000-0790 원도를 씀"""
    y = -3.15; W_, K_ = mat('lab', '#CFCBC4', .6), mat('lab2', '#050506', .6); bx, bz = 333.5, 839
    # 이 글꼴은 Blender 에서 크기의 0.53 배(숫자)·0.64 배(한글)·0.52 배(영문 대문자)가 실제 높이: 19 -> 10 mm, 7.9 -> 5 mm, 12.4 -> 6.4 mm
    # (번호, 재질, x, [(z, 줄)]) 첫 줄은 번호 옆. 전원 버튼이 x 237.4~254.6, z 801~819 라서 그 높이의 줄은 80 mm 이하
    # 자리와 문구는 front_text_fit.py (글자 밑선 기준) 하나에서만 관리. 여기는 글자 가운데라 높이의 반을 더함
    import front_text_fit as T
    fonts = {w: bpy.data.fonts.load(p) for w, p in T.WT.items()}
    def put(q, x, z, cap, ref, mt):
        for t, c, rf, w, dx in T.parts(q, cap, ref)[0]:      # Blender 글자 크기 = PIL 글꼴 크기(px)/K 와 같은 em, 실제 높이로 맞춤
            cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = K; cu.font = fonts[w]; cu.align_y = 'TOP_BASELINE'
            o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); bpy.context.view_layer.update()
            want = T.font(c, rf, w).getlength(t)/T.K - .1*c; s_ = want/(o.dimensions.x/K); o.scale = (s_,)*3; o.rotation_euler = (math.pi/2, 0, 0); o.location = ((x+dx)*K, y*K, z*K); cu.materials.append(mt)
    if kind == 'ca':
        wr = max(T.parts(q, 6.4, 'H')[1] for q in T.CA[1])
        for z, q, e_ in zip(T.ZC, *T.CA): put(q, 14, z, 6.4, 'H', K_); put(e_, 586 - wr, z, 6.4, 'H', K_)
    else:
        R, cap, ref = T.BAND[{'kr': '한국', 'us': '미국'}[kind]]
        for z, q in zip(T.ZB[len(R)], R): put(q, 153, z, cap, ref, W_)
    m = W_
    bx, bz = 333.5, 839      # 책 기호는 모든 판에서 띠의 다이얼 오른쪽 위 (16 mm 높이, z831~847; 27인치는 x +43, z +140). 01-02 확정
    # 펼친 책: 폭 18, 높이 15
    for s_ in (-1, 1): curve([(bx, y, bz + 5.5), (bx + s_ * 3.5, y, bz + 7.3), (bx + s_ * 9, y, bz + 6.6), (bx + s_ * 9, y, bz - 6.6), (bx + s_ * 3.5, y, bz - 5.9), (bx, y, bz - 7.7)], .9, m)
    curve([(bx, y, bz + 5.5), (bx, y, bz - 7.7)], .9, m)
BLACK = job.endswith('_black'); ink = BLACK or job.endswith('_ink'); j = job.split('_')[0]
if j in ('free', 'stack'): room2(-.871 if j == 'stack' else 0, j == 'stack')
else: room()
lights(); sun()
if j == 'open': dryer(100, 170, ink, 9.)
else: dryer(0, 0, ink)
if j == 'hero': cam((-.92, -2.25, 1.12), (.30, .1, .585), 66, 5.6, (.2, -.03, .6))
elif j == 'front': cam((.3, -3.3, .85), (.3, 0, .56), 70)
elif j == 'control': cam((.10, -.72, 1.0), (.37, 0, .772), 62, 5.6, (.33, -.01, .8))
elif j == 'panel': cam((.30, -1.25, .93), (.30, 0, .775), 66)
elif j == 'edge': cam((-.30, -.52, .93), (.12, -.02, .675), 60, 5.6, (.12, -.03, .69))
elif j == 'open': cam((-1.0, -2.45, 1.3), (.42, -.1, .56), 72, 8, (.3, 0, .6))
elif j == 'hinge': cam((.95, -.75, .80), (.52, -.02, .56), 60)
elif j == 'free': cam((-1.35, -2.6, 1.35), (.42, .15, .50), 58, 8, (.2, -.03, .6))
elif j == 'stack': cam((-1.55, -3.6, .62), (.36, .15, -.02), 58, 8, (.2, -.03, .5))
elif j == 'label': cam((.3, -.95, 1.25), (.3, -.03, .735), 78)
if os.environ.get('LABEL'): safety_label(os.environ['LABEL'])
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
