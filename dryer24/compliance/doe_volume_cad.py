"""미국 10 CFR 430 부록 D2 3.1 드럼 부피 (CAD STEP). 결과에서 속 빈 리프터 안 1.03 L 를 더 뺀다 (STEP 은 PP 살 0.35 L 만 빠짐, 겉 부피 1.38 L).
용량은 0.1 cu ft 로 반올림 (D2 3.1): 4.35 cu ft = 123.18 L 이상이면 4.4 = 표준형. 목표 공칭 122.0 L 이하."""
import cadquery as cq, os, sys
P='/mnt/project-files/dryer24/hp10/out/parts/'
def ycyl(d,y0,y1,x,z): return cq.Solid.makeCylinder(d/2,y1-y0,cq.Vector(x,y0,z),cq.Vector(0,1,0))
def box(a,b,c,d,e,f): return cq.Solid.makeBox(b-a,d-c,f-e,cq.Vector(a,c,e))
cut=['drum_lifters_x3','lint_housing','lint_felt_bridge','lint_bridge_spring','front_felt_seal','front_felt_foam','front_lip_ring','front_bulkhead','front_panel','door_gasket','drum_front_ring','drum_rear_head','drum_shell','moisture_bars','lint_filter']
S={n:cq.importers.importStep(P+n+'.step').val() for n in cut}
def run(name,front_r,thr,y0,lint,bowl=36):
    env=ycyl(556,95,565,300,538).fuse(ycyl(2*front_r,61,96,300,538)).fuse(ycyl(2*thr,y0,61.5,300,530))
    if lint: env=env.cut(box(150,450,59,90.9,250,352))   # 린트 창은 드럼 쪽 면에서 막음
    env=env.cut(ycyl(350,-8,bowl,300,530))
    v0=env.Volume()/1e6; d={}
    for n in cut:
        i=env.intersect(S[n]); v=i.Volume()/1e6
        if v>.01: d[n]=round(v,2)
        env=env.cut(S[n])
    V=env.Volume()/1e6; print(name,round(V,2),'L',round(V/28.3168,3),'cu ft',d,flush=True)
run('설계와 같은 경계',273,196,-4,False)
run('인증 경계 (창 막음, 펠트 안 r258, 목 r190)',258,190,0,True)
run(' 린트 속 포함',258,190,0,False)
run(' 인증 경계, 볼 60',258,190,0,True,60)
run(' 린트 속 포함, 볼 60',258,190,0,False,60)
