# (가) 서비스 마개 눌림 자리  (나) 앞판 뒤 혀 + 옆판 턱 노치 + 10 mm 내림
exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
def fr(d,x0,x1,z0,z1,y0,g): # 앞 y0 에서 바깥 (x0..), 뒤로 d 들어가며 g 만큼 좁아짐
    a=cq.Workplane('XZ',origin=(0,y0,0)).center((x0+x1)/2,(z0+z1)/2).rect(x1-x0,z1-z0).workplane(offset=-d).rect(x1-x0-2*g,z1-z0-2*g).loft().val(); return a
O=(43.5,98.5,78.5,110.5)
fp=L('front_panel'); holes=[Y(10,60,95,-9,9),Y(6,86,95,-9,9),Y(1.7,73,95,-9,9)]
flat=fp.fuse(B(48,95,0,.8,83,107)); out=fr(1.5,*O,.8,3); inn=fr(1.5,*O,0,3)
new=flat.fuse(out).cut(inn)
bur=Y(2.8,73,95,2.3,4.0)
new=new.fuse(bur)
for h in holes: new=new.cut(h)
cap=B(48.5,93.5,.5,1.5,83.5,106.5).fuse(Y(9.8,60,95,1.5,4.5),Y(5.8,86,95,1.5,4.5),Y(6.2,73,95,-.8,1.5)).cut(Y(4.2,73,95,-2,.7),Y(2.25,73,95,-2,2)).cut(B(67,75,1.0,1.5,83,84.5))
scr=Y(3.9,73,95,-.8,.7).fuse(Y(2,73,95,.7,5.7))
print('앞판 조각',len(new.Solids()),'마개 조각',len(cap.Solids()),'마개x앞판',round(cap.intersect(new).Volume(),2))
add=new.cut(fp)
print('누른 강판이 닿는 것',hit(add,('front_panel','service_cap')),'마개',hit(cap,('front_panel','service_cap')),'나사',hit(scr,('front_panel','service_cap')))
for n in('kick_flap','serial_sleeve','ebox','label_manual','hp_module_lower'):
    print(n,'마개',round(cap.distance(L(n)),2),'나사',round(scr.distance(L(n)),2),'강판',round(add.distance(L(n)),2))
for n,s in(('front_panel_emboss',new),('service_cap_1p0',cap)): cq.exporters.export(cq.Workplane(s),n+'.step')
print('--- 혀')
s=L('side_panel_R')
for z in(456,713): print('옆판 앞 턱',[ (round(y,1),[bb(q)[:2] for q in s.intersect(B(560,601,y,y+.1,z,z+1)).Solids()]) for y in(2.3,2.7,3.1,5,12)])
T={}
for sd in(0,1):
    m=lambda a,b:(a,b) if not sd else (600-b,600-a)
    for z in(456,604): T[('경첩',sd,z)]=(m(541.2,592),(3.2,7.2),z,14)
    for z in(713,770): T[('위',sd,z)]=(m(572,592),(3.2,4.4),z,12)
for k,((x0,x1),(y0,y1),z,h) in T.items():
    r={'제자리':hit(B(x0,x1,y0,y1,z-h/2,z+h/2)),'내림 10':hit(B(x0,x1,y0,y1,z-h/2,z+h/2+10)),'앞에서 들어옴':hit(B(x0,x1,y0-25,y1,z-h/2+10,z+h/2+10),('front_panel','control_skin','band_drawer','kick_flap','home_lip','band_control_homelip')+tuple(n for n in BD if n.startswith(('door','hinge','glass','finger','ui_','button','pin_'))))}
    print(k,r)
