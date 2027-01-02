# 물 세척 가지 (branch_autowash) 와 함께 넣을 때: 겹침, 모듈 윗판 합치기
import cadquery as cq,os
H=os.path.dirname(os.path.abspath(__file__)); W=H+"/../branch_autowash/parts/"; B=H+"/parts/"
L=lambda p:cq.importers.importStep(p).val(); V=cq.Vector
def box(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
new={f[:-5]:L(B+f) for f in sorted(os.listdir(B)) if f.endswith(".step") and f!="hp_module_upper.step"}
wash={f[:-5]:L(W+f) for f in sorted(os.listdir(W)) if f.endswith(".step")}
u=wash["hp_module_upper"]; u2=u.cut(box(152.5,447.5,45,62.01,245,253)).fuse(box(150,450,42,45,246.5,252)).clean()
wash["hp_module_upper"]=u2
print("합친 윗판: 부피",round(u.Volume()),"->",round(u2.Volume()),"덩이",len(u.Solids()),"->",len(u2.Solids()))
bad=0;near=[]
for a,s in new.items():
    for b,t in wash.items():
        d=s.distance(t)
        if d<1e-3:
            v=s.intersect(t).Volume()
            if v>.5: bad+=1; print("겹침",a,b,round(v,1))
        if d<15: near.append((round(d,2),a,b))
for k in ("wash_nozzle_bar","wash_hose","wash_valve","wash_valve_holder"):
    print(k,"가장 가까운 새 부품",min((round(s.distance(wash[k]),1),a) for a,s in new.items()))
for k in ("plinth_filter_cassette","plinth_sponge","evap_guard","wash_nozzle_bar"):
    print("합친 윗판 ~",k,"거리",round(u2.distance(wash[k]),2),"겹침",round(u2.intersect(wash[k]).Volume(),1),"(고치기 전",round(u.intersect(wash[k]).Volume(),1),")")
print("겹침 수",bad); print(sorted(near)[:8])
