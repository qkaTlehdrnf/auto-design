"""E50 스피커 통 3차 (생산기술 셋 나눔, 전장 앞 칸 30~32 cm3). Ø50 IP67 스피커. python speaker_box.py
앞 벽 (조작부 받침 ui_carrier 에 합침) + 통 (옆 벽·배플·뒤 칸 벽) + 뒤 뚜껑 (스피커를 넣은 뒤 초음파 붙임) + 기포 고무 1 mm. 나사 4."""
import cadquery as cq,os,glob,math
D=os.path.dirname(os.path.abspath(__file__))+'/';P=D+'../../hp10/out/parts/';V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane().box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0)); K=cq.Compound.makeCompound
X0,X1,Z0,Z1,T=347.,453.,781.,835.,2.; YW,YG,YT=13.,15.,15.7      # 앞 벽 앞면 (부저와 2.1), 고무 자리, 통 앞 끝 (고무 1.0 이 0.7 로 눌림)
B=21.1; YL=41.; R0,R1=347.,453.                                   # 배플 앞면, 뒤 끝. 뒤 칸이 폭 전체 (옆 주머니 없앰)
W=[(350+20.75*k,367+20.75*k) for k in range(5)]
wall=bx(X0,X1,YW,YW+T,Z0,Z1).fuse(bx(X0,X1,YW,YT,Z0,Z0+T).cut(bx(X0+T,X1-T,YW+T,20,0,900)) if 0 else bx(X0,X1,YW,YW+T,Z0,Z0+T),*[bx(x-.75,x+.75,YW+T-.1,YW+T+4,Z0+6,Z1-4) for x in(373,427)])
tub=bx(X0,X1,YT,YL-T,Z0,Z1).cut(bx(X0+T,X1-T,YT-1,B,Z0+T,Z1-T),bx(X0+T,X1-T,B+T,YL,Z0+T,Z1-T),cy(400,808,23,B-1,B+T+1))
tub=tub.cut(*[bx(a,b,YT-1,B-.2,Z0-1,Z0+T+.1) for a,b in W])       # 창: 앞 칸 바닥 (소리와 물). 앞 벽 밑은 받침 살 창과 이어짐
ears=[(343.3,788),(343.3,828),(456.7,788),(456.7,828)]
tub=tub.fuse(*[cy(x,z,3.7,YT,YT+6).fuse(bx(min(x,X0+.5 if x<400 else X1-.5),max(x,X0+.5 if x<400 else X1-.5),YT,YT+6,z-3.7,z+3.7)) for x,z in ears]).cut(*[cy(x,z,1.7,YT-1,YT+7) for x,z in ears])
wall=wall.fuse(*[cy(x,z,3.7,YW,YW+T).fuse(bx(min(x,X0+.5 if x<400 else X1-.5),max(x,X0+.5 if x<400 else X1-.5),YW,YW+T,z-3.7,z+3.7)) for x,z in ears]).cut(*[cy(x,z,1.25,YW-1,YW+T+1) for x,z in ears])
lid=bx(X0,X1,YL-T,YL,Z0,Z1).fuse(bx(X0+T+.1,X1-T-.1,YL-T-1.5,YL-T+.1,Z0+T+.1,Z1-T-.1).cut(bx(X0+T+1.6,X1-T-1.6,0,99,Z0+T+1.6,Z1-T-1.6)))
spk=cy(400,808,24.9,B+T,B+T+3).fuse(cy(400,808,15,B+T+3,B+T+14))
gas=bx(X0,X1,YG,YT,Z0,Z1).cut(bx(X0+T,X1-T,0,99,Z0-1,Z1-T)).fuse(bx(X0,X1,YG,YT,Z0,Z0+T).cut(*[bx(a,b,0,99,0,900) for a,b in W]))
vf=(X1-X0-2*T)*(B-YW-T)*(Z1-Z0-2*T)/1e3-2*1.5*4*44/1e3; vr=(X1-X0-2*T)*(YL-T-B-T)*(Z1-Z0-2*T)/1e3-spk.Volume()/1e3
print('앞 칸 cm3',round(vf,1),'뒤 칸 (스피커 뺌)',round(vr,1),'덩어리',len(wall.Solids()),len(tub.Solids()),len(lid.Solids()),'무게 g',[round(q.Volume()*1.1e-3) for q in(wall,tub,lid)],'스피커 겹침',[round(spk.intersect(q).Volume(),1) for q in(tub,lid)],'서로',round(tub.intersect(wall).Volume(),2),round(tub.intersect(lid).Volume(),2))
win=K([bx(a,b,1.,YW,776.2,Z0) for a,b in W])
allp=K([wall,tub,lid])
r=[]
for p in glob.glob(P+'*.step'):
    k=os.path.basename(p)[:-5]
    if k.startswith('e50'): continue
    q=cq.importers.importStep(p).val();b=q.BoundingBox()
    if b.xmin<462 and b.xmax>338 and b.ymin<45 and b.ymax>0 and b.zmin<840 and b.zmax>776: r.append((k,round(sum(q.intersect(o).Volume() for o in(wall,tub,lid)),1),round(q.distance(allp),2)))
print('겹침, 거리',r)
for n,o in(('speaker_front_wall',wall),('speaker_tub',tub),('speaker_lid',lid),('speaker_gasket',gas),('speaker_window_cut',win)): cq.exporters.export(cq.Workplane().add(o),D+n+'.step')
