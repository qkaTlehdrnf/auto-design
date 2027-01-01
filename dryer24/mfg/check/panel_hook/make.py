# 앞판 필터 구멍 턱 + 세로로 딴 스프링 혀 (한쪽 둘) / 모듈 앞 벽 안면에 z 로 곧은 걸림 줄 (위아래 금형으로 빠짐, 슬라이드 없음)
import cadquery as cq,glob,os,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/'; O='/root/mfg/check/panel_hook/'; L=lambda n:cq.importers.importStep(P+n+'.step').val(); V=cq.Vector
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
fp,m=L('front_panel'),L('hp_module_lower'); mir=lambda s:s.mirror('YZ',V(302.5,0,0)) # 모듈 벽 가운데
mip=lambda s:s.mirror('YZ',V(300,0,0))                                                  # 앞판 구멍 가운데
C=302.5-300
fl=[B(158.2,159,0,17,49,238),mip(B(158.2,159,0,17,49,238))]
def tab(z,s):   # 길이 55, 폭 8 (y 8.3~16.3), 끝이 벽 쪽으로
    tip={0:154.5,1:153.4+.0}[s]
    if s==1: tip=600-450.5   # 오른쪽: 걸림 줄 끝 x448.7 에 1.8 겹치게 → 거울 자리
    return cq.Workplane('XZ',origin=(0,16.3,0)).polyline([(158.2,z),(159,z),(tip+.8,z+35),(tip+.8,z+55),(tip,z+55),(tip,z+35)]).close().extrude(8).val()
Lt=[tab(52,0),tab(155,0)]; Rt=[mip(tab(52,1)),mip(tab(155,1))]
sl=[B(157.6,159.6,7.8,16.8,z+.8,z+56) for z in(52,155)]; sl+=[mip(s) for s in sl]
f0=fl[0].fuse(*fl[1:]).cut(*sl); pan=fp.fuse(f0).fuse(*Lt,*Rt).clean()
rib=cq.Workplane('XY',origin=(0,0,39.5)).polyline([(152.9,3.2),(153.1,3.2),(156.3,6.6),(156.3,7.0),(152.9,7.0)]).close().extrude(175.5).val()
mod=m.fuse(rib,mir(rib)).clean()
iv=lambda a,b:round(a.intersect(b).Volume(),2)
print('앞판',pan.isValid(),len(pan.Solids()),'모듈',mod.isValid(),len(mod.Solids()),'(원래',len(m.Solids()),') 겹침',iv(pan,mod),'더한 g',round((mod.Volume()-m.Volume())*1.05e-3,1))
for d in(1.2,1.4,2): print('앞으로',d,'당기면 겹침',iv(pan.moved(cq.Location(V(0,-d,0))),mod))
for s,n in((Lt[1],'왼'),(Rt[1],'오른')): b=s.BoundingBox(); print(n,'혀 끝 x',round(b.xmin,2),round(b.xmax,2))
new=f0.fuse(*Lt,*Rt)
for f in glob.glob(P+'*.stl'):
    n=os.path.basename(f)[:-4]; b=trimesh.load(f).bounds
    if n in('front_panel','hp_module_lower') or not(b[0][0]<446 and b[1][0]>153 and b[0][1]<16 and b[1][1]>0 and b[0][2]<246 and b[1][2]>41): continue
    if not os.path.exists(P+n+'.step'): print('STEP 없음',n); continue
    s=L(n); print(n,'겹침',iv(new,s),'거리',round(new.distance(s),2))
for s,n in((pan,'front_panel_hook'),(mod,'hp_module_lower_hook')): cq.exporters.export(cq.Workplane().add(s),O+n+'.step')
E=205000
for sh in(-1.3,0,1.3):
    d=1.8+sh; print('앞판-모듈 옆 어긋남',sh,'걸림 깊이',round(d,1),'혀 하나 힘 N',round(E*8*.512/(4*55**3)*d,1),'응력 MPa',round(1.5*E*.8*d/55**2))
print('50 N 을 혀 하나가 받을 때 폭 방향 굽힘 MPa',round(6*50*37/(.8*64)))
