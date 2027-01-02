from fs_acc import *
M=('fire_sense_holder','fire_sense_screw','fire_sense_foam','ntc_fire','ntc_air_out','thermal_fuse')
MV=[n for n in J if n.startswith('hp_module') or n in('module_seal_gasket',)]
print(MV)
H=[(n,L(n)) for n in M]+[('lint_housing',L('lint_housing'))]
def t(d):
    o=[]
    for n in MV:
        x=L(n).translate(V(*d))
        for h,y in H:
            if ov([x.BoundingBox().xmin,x.BoundingBox().xmax,x.BoundingBox().ymin,x.BoundingBox().ymax,x.BoundingBox().zmin,x.BoundingBox().zmax],[y.BoundingBox().xmin,y.BoundingBox().xmax,y.BoundingBox().ymin,y.BoundingBox().ymax,y.BoundingBox().zmin,y.BoundingBox().zmax]):
                v=x.intersect(y).Volume()
                if v>.5:o.append((n,h,round(v)))
    return o
for d in((0,3,0),(0,8,0),(0,15,0),(0,60,0),(0,30,2),(0,30,3),(0,0,2),(0,0,3),(2,0,0),(3,0,0),(6,0,0)):print(d,t(d))
import sys;sys.exit()
# 필터 구멍으로 손·솔: 필터 뺀 채 위에서 머리까지
for x0 in(485,495,500):print('위에서 봉 Ø8 x',x0,hit(cq.Solid.makeCylinder(4,90,V(x0,75,260.5),V(0,0,1)),('lint_filter',)+M))
