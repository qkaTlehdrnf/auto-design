"""도는 부품(드럼 묶음·벨트·풀리·임펠러)과 멈춘 부품 사이 가장 좁은 틈. 24인치와 비교. 벨트 길이 공차는 흔들 모터 각으로 따로."""
import cadquery as cq,json,os,sys
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); S24="/mnt/project-files/dryer24/hp10/out/parts/"
ROT=["drum_shell","drum_rear_head","drum_belt","fan_impeller_FC170x80","drum_motor_pulley","defl_pulley"]
b27={k:v["bb"] for k,v in json.load(open(H+"/parts.json")).items()}; b24={k:v["bb"] for k,v in json.load(open("/tmp/bb24.json")).items()}
SKIP={"drum_shell","drum_front_ring","drum_rear_head","drum_spider","drum_hub","drum_lifters_x3","drum_belt","drum_motor_pulley","defl_pulley","drum_motor","fan_motor_inner","defl_pulley_bracket","evaporator","condenser","front_felt_seal","rear_felt_seal"}|{f"drum_roller_{i}" for i in(1,2)}|{f"drum_hall_ma{a}_{i}" for a in("gnet","g_holder") for i in(1,2)}
def ld(d,n): return cq.Compound.makeCompound([s for q in cq.importers.importStep(d+n+".step").vals() for s in q.Solids()])
def job(a):
    d,r=a; bb=b27 if d=="27" else b24; D=H+"/parts/" if d=="27" else S24; R=ld(D,r); x=bb[r]; out=[]
    for n,y in bb.items():
        if n in SKIP: continue
        if all(x[2*k]-15<y[2*k+1] and y[2*k]-15<x[2*k+1] for k in range(3)):
            m=R.distance(ld(D,n))
            if m<12: out.append((round(m,1),n))
    return d,r,sorted(out)[:12]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex: q=list(ex.map(job,[(d,r) for r in ROT for d in(sys.argv[1:] or ("27","24"))]))
    json.dump(q,open(H+"/clearance.json","w"),ensure_ascii=False,indent=0)
    for a in q: print(*a)
