import cadquery as cq,glob,math
from multiprocessing import Pool
D='/mnt/project-files/dryer24/hp10/out/parts/';B='/mnt/project-files/dryer24/hp10/branch_roller/parts/'
L=lambda p:cq.importers.importStep(p).val()
T=['pipe_suction','pipe_discharge','pipe_liquid','pipe_aux_out','capillary_tube','capillary_foam','hp_module_upper','ntc_cond_out_wire','motor_guard','rear_duct','cap_clip_post','condenser','evaporator','drier_clip_1','hv_harness']
def job(a):
    name,d=a   # d: 뒤 롤러 자리에서 드럼이 내려간 (dx,dz)
    s=L(D+'drum_shell.step');yf=YF;yr=535.
    # 앞 롤러 y 를 축으로 기울임: z 처짐과 x 밀림
    az=math.degrees(math.atan2(d[1],yr-yf));ax=math.degrees(math.atan2(d[0],yr-yf))
    s=s.rotate(cq.Vector(0,yf,538),cq.Vector(1,yf,538),az).rotate(cq.Vector(300,yf,0),cq.Vector(300,yf,1),-ax)
    c=s.BoundingBox()
    return name,[(t,round(s.distance(L(D+t+'.step')),1)) for t in T if glob.glob(D+t+'.step')],[round(v,1) for v in(c.xmin,c.xmax,c.ymin,c.ymax,c.zmin,c.zmax)]
fr=[x for x in glob.glob(D+'*roller*')+glob.glob(D+'*ROLLER*') if x.endswith('step')]
print([x.split('/')[-1] for x in fr])
bb=[(x.split('/')[-1],L(x).BoundingBox()) for x in fr]
for n,b in bb: print(n,[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
w=L(B+'drum_earth_wiper.step').BoundingBox();print('wiper',[round(v,1) for v in(w.xmin,w.xmax,w.ymin,w.ymax,w.zmin,w.zmax)])
YF=103.;print('yf',YF)
c,sn=math.cos(math.radians(37.5)),math.sin(math.radians(37.5))
# 바퀴가 부서져 허브 (Ø22) 로 내려앉음: 반지름 10. 한쪽만이면 다른 롤러 둘레로 돌아 움직임: 그 롤러 방향 거리는 유지
def one(R):  # 오른쪽 롤러 방향 u=(sin52.5,-cos52.5), 왼쪽 v=(-sin52.5,-cos52.5); p.u=R, p.v=0
    s5,c5=math.sin(math.radians(52.5)),math.cos(math.radians(52.5))
    return (R/(2*s5),-R/(2*c5))
J=[('정상',(0,0)),('오른쪽 바퀴 깨짐, 허브로 (10)',one(10)),('오른쪽 바퀴·베어링 없음, 축으로 (17)',one(17)),('왼쪽 허브로',(-one(10)[0],one(10)[1]))]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap(job,J):print(r,flush=True)
