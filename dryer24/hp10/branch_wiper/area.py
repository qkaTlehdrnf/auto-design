# 아래로 지나는 바람 구멍: 높이마다 자른 단면을 겹쳐 남는 넓이 (mm2). 수직으로 보이는 빈 곳만 셈.
import trimesh,os
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
B=os.path.dirname(os.path.abspath(__file__))+"/parts/"
def sec(k,z):
    s=trimesh.load(B+k+".stl").section(plane_origin=[0,0,z],plane_normal=[0,0,1]); q=Polygon()
    if s is None: return q
    for e in s.discrete:
        if len(e)>3: q=q.symmetric_difference(Polygon(e[:,:2]).buffer(0))
    return q
r=17-2.4; hole=unary_union([box(172,61.5-r,428,61.5+r),Point(172,61.5).buffer(r),Point(428,61.5).buffer(r)])
u=[]
for k,zs in {"lint_housing":(253,255),"belt_cage":(256.5,258,260,261),"felt_bottom":(261.7,),"cage_seal":(255.7,),"roller_idle":(257.5,263),"roller_drive":(257.5,263),"hp_module_upper":(247,249,251)}.items(): u+=[sec(k,z) for z in zs]
print("아래 구멍",round(hole.area),"막는 것 빼고",round(hole.difference(unary_union(u)).area),"| 2판 계산에 쓴 값 6960")
