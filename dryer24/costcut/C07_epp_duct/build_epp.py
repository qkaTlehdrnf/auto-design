"""C07 뒤 바람통 EPP 한 덩이 (가지 CAD; 본 조립은 안 건드림). 좌표 = hp10 조립 좌표 (mm)"""
import cadquery as cq,json,glob,os,sys,math
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
S=sys.argv[1]; O=sys.argv[2]; os.makedirs(O,exist_ok=True)
V=cq.Vector
def cyl(d,y0,y1,x,z): return cq.Solid.makeCylinder(d/2,y1-y0,V(x,y0,z),V(0,1,0))
def box(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
CX,CZ=300.,538.; R=278.      # 드럼 반지름
Y0,YB,Y1=588.,640.,644.7     # 앞면 (칸막이 586 과 사이에 EPDM 스펀지 4.3 -> 2.0), 안 뒷벽, 바깥 (뒤판 646.2 와 1.5, 안 닿음)
nx0,nx1=302.,441.            # 목 안쪽 폭 (지금과 같은 139)
W=9.0
outer=cyl(2*R-40+24,Y0,Y1,CX,CZ).fuse(cyl(2*R+4,Y0,Y0+6,CX,CZ)).fuse(box(nx0-W,nx1+W,Y0,Y1,254.5,CZ-180))
inner=cyl(2*R-40,Y0-1,YB,CX,CZ).fuse(box(nx0,nx1,Y0-1,YB,250,CZ-180))
core=cyl(137,Y0+.8,Y1,CX,CZ)   # 베어링 잔 플랜지 (y586~588) 를 피함
d=outer.cut(inner).fuse(core).cut(cyl(118,Y0-1,Y1+1,CX,CZ)).cut(cyl(12,627,660,420,420))
for k in(1,2):
    x=nx0+139*k/3; d=d.fuse(box(x-3,x+3,Y0,YB+.5,266,304))   # 안내 날개 6 mm (발포라 얇게 못 함)
SCR=[(558.42,632.06),(437.5,776.16),(162.5,776.16),(41.58,632.06),(162.5,299.84),(538.16,400.5)]   # 지금 나사 자리 그대로
for x,z in SCR: d=d.fuse(cyl(22,Y0,Y0+8,x,z))
for x,z in SCR: d=d.cut(cyl(8,Y0-1,Y0+9,x,z))      # 강 통 Ø8x8 (EPP 가 안 눌리게)
d=d.clean()
b=d.BoundingBox();print("bbox",[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],"cm3",round(d.Volume()/1000),"덩이",len(d.Solids()))
cq.exporters.export(cq.Workplane(obj=d),O+"/rear_duct_epp.step");cq.exporters.export(cq.Workplane(obj=d),O+"/rear_duct_epp.stl",tolerance=.3,angularTolerance=.2)
skip={"rear_duct","rear_duct_foam"}
res=[]
NEAR="rear_panel rear_panel_stiffener rear_bulkhead ntc_grommet ntc_air_in rear_felt_seal rear_felt_foam drum_hall_conn drum_hall_carrier fan_housing_rear bearing_cup_tie bearing_cup_press tie_weldnut_1 tie_weldnut_2 tie_weldnut_3 hose_clip_4 rb_corner_doubler drum_rear_head rb_standoff_1 rb_standoff_2 rb_standoff_3 side_panel_L side_panel_R harness_sensor harness_drive inlet_hose drain_hose top_panel".split()
for f in [S+"/"+n+".step" for n in NEAR if os.path.exists(S+"/"+n+".step")]:
    n=os.path.basename(f)[:-5]
    if n in skip or "scr_duct" in n: continue
    try:q=cq.Compound.makeCompound(cq.importers.importStep(f).vals());c=q.BoundingBox()
    except Exception:continue
    if c.ymax<580 or c.xmin>b.xmax+5 or c.xmax<b.xmin-5 or c.zmin>b.zmax+5 or c.zmax<b.zmin-5:continue
    g=D(d.wrapped,q.wrapped).Value();v=0
    if g<1e-3:
        v=sum(s.Volume() for s in d.intersect(q).Solids())
    res.append((n,round(g,2),round(v,1)));
res.sort(key=lambda r:r[1]);print([r for r in res if r[1]<6])
json.dump(res,open(O+"/check.json","w"))
