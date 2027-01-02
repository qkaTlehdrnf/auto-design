# 뒤 롤러 가지 2판 (바퀴 Ø50) 이 깨졌을 때 드럼과 둘레 부품 거리. 17:33 STEP. 거리는 덩어리마다 재고 상자 거리로 거른다 (OCC 헛 0 막기)
import cadquery as cq,glob,math,os
from multiprocessing import Pool
D='/mnt/project-files/dryer24/hp10/out/parts/';B='/mnt/project-files/dryer24/hp10/branch_roller/parts/'
L=lambda p:cq.importers.importStep(p).val()
T=['pipe_suction','pipe_discharge','pipe_liquid','pipe_aux_out','capillary_tube','hp_module_upper','ntc_cond_out_wire','rear_duct','condenser','evaporator','hv_harness','harness_sensor']
g=lambda b:(b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def bd(a,b):
    a=g(a);b=g(b);return sum(max(0,a[i]-b[i+3],b[i]-a[i+3])**2 for i in range(3))**.5
def dist(a,o,lim=45):
    best=None
    for q in (o.Solids() or [o]):
        for p in (a.Solids() or [a]):
            lo=bd(p.BoundingBox(),q.BoundingBox())
            if lo>(best if best is not None else lim): continue
            d=p.distance(q); best=max(d,lo) if best is None else min(best,max(d,lo))
    return None if best is None else round(best,1)
YF,YR=103.,535.
def job(a):
    name,d=a;s=L(D+'drum_shell.step')
    s=s.rotate(cq.Vector(0,YF,538),cq.Vector(1,YF,538),math.degrees(math.atan2(d[1],YR-YF))).rotate(cq.Vector(300,YF,0),cq.Vector(300,YF,1),-math.degrees(math.atan2(d[0],YR-YF)))
    o=[(t,dist(s,L(D+t+'.step'))) for t in T if os.path.exists(D+t+'.step')]
    o+=[('B:'+os.path.basename(f)[:-5],dist(s,L(f),12)) for f in sorted(glob.glob(B+'*.step')) if not any(k in f for k in('drum_','roller_wheel'))]
    return name,[x for x in o if x[1] is not None]
def one(R):
    t=math.radians(52.5);return (R/(2*math.sin(t)),-R/(2*math.cos(t)))
J=[('정상',(0,0)),('오른쪽 허브까지 14',one(14)),('오른쪽 축까지 21',one(21)),('왼쪽 축까지 21',(-one(21)[0],one(21)[1]))]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap(job,J):print(r,flush=True)
