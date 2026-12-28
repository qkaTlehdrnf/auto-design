import trimesh,json,os,glob,numpy as np
R='/mnt/project-files/dryer24/hp10/out/'; P=json.load(open(R+'parts.json')); D=R+'parts/'
L=lambda n:trimesh.load(D+n+'.stl',force='mesh')
late=('side_panel','front_panel','top_panel','rear_panel','front_bulkhead','rear_bulkhead','drum','front_felt','front_lip','lint','water','tank','door','hinge','control','harness','controller','knob','display','button','plinth','roller','rb_','bearing','rear_duct','rear_felt','belt','latch','circlip','ui_','moisture','power_cord')
def run(tag,ex):
    m=trimesh.collision.CollisionManager(); N=[]
    for p in glob.glob(D+'*.stl'):
        n=os.path.basename(p)[:-4]
        if ex and any(k in n for k in late): continue
        if n.startswith('FAST__') and ex: continue
        m.add_object(n,trimesh.load(p,force='mesh')); N.append(n)
    def bx(x0,x1,y0,y1,z0,z1): return trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]])
    for nm,b in {'고압 앞 손 90x60, 앞으로 150':bx(69,159,-115,34,98,158),'저압 앞 손 90x60':bx(-9,81,-115,34,98,158),'고압 커넥터 자리 40x30x60':bx(94,134,-22,38,113,143),'저압 커넥터 자리 40x30x60':bx(16,56,-22,38,113,143),'전원 뒤 손 80x70 y309~440':bx(5,85,309,440,30,100),'전원 커넥터 30x25x60':bx(25,55,309,369,48,73),'주 접지 너트 공구 Ø14':trimesh.creation.cylinder(7,segment=[[75,325,26],[75,325,330]])}.items():
        c,k=m.in_collision_single(b,return_names=True); print(tag,nm,sorted(k)[:8] if c else '빔')
    return N
N=run('M52 때',True); print(len(N),[n for n in N][:60])
run('완성품',False)
