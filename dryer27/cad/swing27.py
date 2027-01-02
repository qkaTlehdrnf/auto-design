"""문을 경첩 핀 둘레로 열 때 멈춘 부품과 겹침 (27 과 24 나란히). 겹침 mm3"""
import cadquery as cq,json,sys,os
from cadquery import Vector as V
from concurrent.futures import ProcessPoolExecutor
H="/mnt/project-files/dryer27/cad/parts/"; S="/mnt/project-files/dryer24/hp10/out/parts/"
ld=lambda d,n:[s for q in cq.importers.importStep(d+n+".step").vals() for s in q.Solids()]
MV=["door_ring","door_frame","hinge_glass_pad","door_trim","door_lens","door_bowl","hinge_door","door_gasket","latch_hook","glass_pads","hinge_barrel_1","hinge_barrel_2","pin_plug_1","hinge_pin"]
FX=["front_panel","hinge_fixed","finger_guard","door_seal_soft","control_skin","band_control_homelip","kick_flap","side_panel_R","hinge_tap_1","knob","blank_cover","front_lip_ring","hinge_bush_1","hinge_bush_2","door_catch","door_switch","lint_housing","front_bulkhead"]
def job(a):
    d,g=a; D=H if d=="27" else S; b=cq.Compound.makeCompound(ld(D,"hinge_pin")).BoundingBox(); px,py=(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2; out=[]
    F=[(n,s,s.BoundingBox()) for n in FX if os.path.exists(D+n+".step") for s in ld(D,n)]
    for m in MV:
        for s in (ld(D,m) if os.path.exists(D+m+".step") else []):
            s=s.rotate(V(px,py,0),V(px,py,1),g); x=s.BoundingBox()
            for n,u,y in F:
                if x.xmin<y.xmax and y.xmin<x.xmax and x.ymin<y.ymax and y.ymin<x.ymax and x.zmin<y.zmax and y.zmin<x.zmax:
                    v=sum(q.Volume() for q in s.intersect(u).Solids())
                    if v>1: out.append((m,n,round(v)))
    return d,g,out
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(job,[(d,g) for g in(0,2,5,10,20,35,50,70,90,107) for d in("27",)]): print(*r,flush=True)
