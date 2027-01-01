"""E50 스피커 통 4차 (01-01 11시; 생산기술 세 가지, 전장 물길 바닥, 인증 171절). Ø50 IP67 스피커. python speaker_box.py
받침 (ui_carrier_fr) = 받침 − speaker_carrier_cut + speaker_front_wall (앞 벽이 뒤판을 대신하고 계단 벽으로 이어져 한 몸).
통 (옆 벽·배플·뒤 칸 벽·아래 물길) + 뒤 뚜껑 (스피커를 넣은 뒤 초음파 붙임) + 기포 고무 1.5 (ㄷ 한 장). 나사 M3 넷, 뒤에서. 앞판은 speaker_panel_notch 만큼 더 땀."""
import cadquery as cq,os,glob,math
D=os.path.dirname(os.path.abspath(__file__))+'/';P=D+'../../hp10/out/parts/';V=cq.Vector
bx=lambda a,b,c,d,e,f:cq.Workplane().box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0)); K=cq.Compound.makeCompound
yz=lambda p,a,b:cq.Workplane('YZ',origin=(a,0,0)).polyline(p).close().extrude(b-a).val()
imp=lambda n:cq.importers.importStep(P+n+'.step').val()
X0,X1,Z0,Z1,T=347.,453.,781.,835.,2.; YW,YG=13.,15.; ST=.8; YT=YG+ST      # 앞 벽 앞면, 고무 자리, 통 앞 끝 (멈춤 턱 0.8)
B=21.1; YL=41.                                                       # 배플 앞면, 뒤 끝
W=[(350+20.75*k,367+20.75*k) for k in range(5)]
EX0,EX1=337.5,462.5; ears=[(343.3,788),(343.3,828),(456.7,788),(456.7,828)]
GR=bx(EX0+T+3,EX1-T-3,4.,13.,782.5,784.)      # 아래 살 홈
# 받침에서 뺄 자리: 뒤판 (y9.1~11.1), 창 사이 아래 살 0.5
cut=K([bx(EX0+T,EX1-T,9.,11.2,785.5,832.5),bx(X0-.2,X1+.2,4.,11.2,780.4,781.),GR,bx(473,492,9.,11.2,807.,825.)])      # 마지막: 기판 뒤 스피커 커넥터 (x475~490, z810~822) 의 창
# 받침에 더할 앞 벽: 벽 + 둘레 계단 벽 + 물길 지붕 (받침 아래 선반을 앞뒤로 늘임) + 소리 막는 세로 살 + 나사 기둥
ww=bx(EX0,EX1,9.1,YG,781,835.5).cut(bx(EX0+T,EX1-T,9,YW,785.5,832.5)).cut(bx(EX0-1,X0-1.5,9,99,780,783.)).cut(bx(X1+1.5,EX1+1,9,99,780,783.))
# 둘레 살과 앞 벽 사이는 메움 (y11.1~13 홈은 금형에 갇힘). 아래 살 4.5 는 앞에서 판 홈으로 1.5 + 1.5
ww=ww.fuse(bx(X0-.2,X1+.2,.3,4.6,781,782.2),*[bx(x-.75,x+.75,YG-.1,YG+4,Z0+6,Z1-4) for x in(373,427)])
ww=ww.fuse(*[bx(a,a+1.2,1.,YG,777.9,781.1) for a in(X0+2.2,X1-3.4)])
wall=ww.fuse(*[cy(x,z,3.3,8.1,YG) for x,z in ears]).cut(*[cy(x,z,1.25,8.,YG+1) for x,z in ears]).cut(GR).clean()      # M3 나사산 6.9
# 통
FL=3.; tn=math.tan(math.radians(FL)); zf=lambda y:776.2+tn*y; RY=22.6
tub=bx(X0,X1,YT,YL-T,Z0,Z1).cut(bx(X0+T,X1-T,YT-1,B,Z0+T,Z1-T),bx(X0+T,X1-T,B+T,YL,Z0+T,Z1-T),cy(400,808,23,B-1,B+T+1))
tub=tub.cut(*[bx(a,b,YT-1,B,Z0-1,Z0+T) for a,b in W])                # 창: 통 안 바닥과 같은 높이, 배플 면까지 = 턱 0
rim=bx(X0-1,X1+1,YT,YT+2.2,Z0,Z1+1).cut(bx(X0+T,X1-T,0,99,Z0-1,Z1-T)); tub=tub.fuse(rim)      # 고무 자리 폭 3
duct=yz([(.2,zf(.2)-1.5),(.2,zf(.2)),(B,zf(B)),(B,Z0+.1),(RY,Z0+.1),(RY,zf(RY)-1.5)],X0,X1)      # 바닥 1.5 (앞으로 3도 내리막) + 뒤 벽
side=[yz([(1.,zf(1)-.2),(1.,780.8),(YT,780.8),(YT,Z0+.1),(B+.1,Z0+.1),(B+.1,zf(B)-.2)],a,a+T) for a in(X0,X1-T)]
tub=tub.fuse(duct,*side)
ear=lambda x,z,r,a,b:cy(x,z,r,a,b).fuse(bx(min(x,X0+.5 if x<400 else X1-.5),max(x,X0+.5 if x<400 else X1-.5),a,b,z-r,z+r))
tub=tub.fuse(*[ear(x,z,3.7,YT,YT+6) for x,z in ears],*[cy(x,z,3.,YG,YT+.1) for x,z in ears]).cut(*[cy(x,z,1.7,YG-1,YT+7) for x,z in ears]).clean()
lid=bx(X0,X1,YL-T,YL,Z0,Z1).fuse(bx(X0+T+.1,X1-T-.1,YL-T-1.5,YL-T+.1,Z0+T+.1,Z1-T-.1).cut(bx(X0+T+1.6,X1-T-1.6,0,99,Z0+T+1.6,Z1-T-1.6)))
spk=cy(400,808,24.9,B+T,B+T+3).fuse(cy(400,808,15,B+T+3,B+T+14))
gas=bx(X0-1,X1+1,YG,YT,Z0+.1,Z1+1).cut(bx(X0+T,X1-T,0,99,Z0-1,Z1-T)).cut(*[cy(x,z,3.2,0,99) for x,z in ears])      # 눌린 모양 0.8 (자유 1.5)
notch=bx(X0-.8,X1+.8,-.1,.9,774.2,782.1)                               # 앞판 (y0~0.8) 에서 더 딸 자리. 유리 띠와 아래 덧판 뒤라 안 보임
HC=(443.,820.); WX=(HC[0]-1.4,HC[0]+1.4)      # 선 구멍: 뒤 뚜껑 (앞뒤로 빠져 옆 코어가 없음; 전장 동의). 선 둘, 가운데 사이 2.8
lid=lid.cut(cy(*HC,3.,YL-T-1,YL+1))
bush=cy(*HC,3.,YL-T,YL).fuse(cy(*HC,4.2,YL,YL+1.5),cq.Solid.makeCone(4.,2.9,2.,V(HC[0],YL-T,HC[1]),V(0,-1,0))).cut(*[cy(x,HC[1],.7,YL-T-4,YL+4) for x in WX]).clean()      # 실리콘 부싱 (끼운 모양). 자유 치수: 목 Ø6.3, 선 구멍 Ø1.1
plug=bx(478.,487.,6.1,18.,812,820)                                   # 커넥터 (꽂은 뒤 높이 12, 9 x 8 이하)
def wire(x0,e):      # 부싱 → 오른쪽 아래로 처짐 (커넥터 아래 끝 z810 보다 10 낮게) → 커넥터 뒤
    pts=[V(x0,45,820),V(x0+5-e,51-e,815),V(460,49-e,803-e),V(472,39-e,798.),V(481+e,30-e,803.),V(482.5+e,18.,816)]
    p=[cq.Edge.makeLine(V(x0,30,820),pts[0]),cq.Edge.makeSpline(pts,tangents=[V(0,1,0),V(0,-1,0)])]
    return cq.Workplane('XZ',origin=(x0,30,820)).circle(.7).sweep(cq.Workplane().add(cq.Wire.assembleEdges(p))).val()
wires=[wire(WX[0],1.25),wire(WX[1],-1.25)]
if __name__=='__main__':
    vf=(X1-X0-2*T)*(B-YG)*(Z1-Z0-2*T)/1e3-2*1.5*4*44/1e3; vr=(X1-X0-2*T)*(YL-T-B-T)*(Z1-Z0-2*T)/1e3-spk.Volume()/1e3
    car=imp('ui_carrier_fr').cut(cut).fuse(wall).clean(); fp=max(imp('front_panel').Solids(),key=lambda o:o.Volume()).cut(notch)
    iv=lambda a,b:round(a.intersect(b).Volume(),2)
    print('앞 칸',round(vf,1),'뒤 칸',round(vr,1),'덩어리: 받침',len(car.Solids()),car.isValid(),'통',len(tub.Solids()),tub.isValid(),'뚜껑',len(lid.Solids()),'고무',len(gas.Solids()),'무게 g 앞 벽',round((car.Volume()-imp('ui_carrier_fr').Volume())*1.1e-3,1),'통',round(tub.Volume()*1.1e-3,1),'뚜껑',round(lid.Volume()*1.1e-3,1))
    print('서로 겹침',{'통-받침':iv(tub,car),'통-뚜껑':iv(tub,lid),'스피커':iv(spk,K([tub,lid])),'고무-통':iv(gas,tub),'고무-받침':iv(gas,car),'통-앞판':iv(tub,fp),'받침-앞판':iv(car,fp)},'통~앞판 거리',round(tub.distance(fp),2))
    print('통을 뒤로 뺄 때',{d:iv(tub.translate(V(0,d,0)),K([car,fp])) for d in(1,3,6,10,20,30)})
    L=sum(0 for _ in()); hh=lambda y:781-zf(y); la=.047+sum(1/((X1-X0-2*T-2.4)*hh(y+.5)) for y in range(0,18))+5/(85*5.3); S=343e3/2/math.pi; print('소리 길 길이/넓이',round(la,3),'봉우리 Hz 약',round(S*(1/(la*vf*1e3))**.5))
    r=[];al=K([wall,tub,lid])
    for p in glob.glob(P+'*.step'):
        k=os.path.basename(p)[:-5]
        if k.startswith('e50') or k=='ui_carrier_fr': continue
        q=fp if k=='front_panel' else imp(k); b=q.BoundingBox()
        if b.xmin<464 and b.xmax>336 and b.ymin<45 and b.ymax>-4 and b.zmin<840 and b.zmax>770: r.append((k,round(sum(iv(q,o) for o in(wall,tub,lid)),1),round(q.distance(al),2)))
    sd=[cy(x,z,3.5,21.9,120) for x,z in ears]; W2=K(wires)      # 드라이버 Ø7
    print('부싱-통·뚜껑',iv(bush,tub),iv(bush,lid),'선-통·뚜껑·부싱·받침·스피커',[iv(W2,o) for o in(tub,lid,bush,car,spk)],'커넥터-받침 틈',round(plug.distance(car),1),'선 둘 서로',iv(*wires),'드라이버-부싱·선',[round(K(sd).distance(o),1) for o in(bush,W2)],'선 가장 낮은 z',round(W2.BoundingBox().zmin,1),'선 길이',[round(w.Volume()/3.14159/.49) for w in wires])
    nb=[(os.path.basename(p)[:-5],imp(os.path.basename(p)[:-5])) for p in glob.glob(P+'*.step') if not os.path.basename(p).startswith(('e50','ui_carrier'))]
    print('선·부싱과 다른 부품',[(n,round(q.distance(K([bush]+wires)),1)) for n,q in nb if q.BoundingBox().xmin<495 and q.BoundingBox().xmax>450 and q.BoundingBox().ymin<90 and q.BoundingBox().ymax>5 and q.BoundingBox().zmin<830 and q.BoundingBox().zmax>790])
    print('겹침, 거리',r)
    for n,o in(('speaker_front_wall',wall),('speaker_carrier_cut',cut),('speaker_tub',tub),('speaker_lid',lid),('speaker_gasket',gas),('speaker_panel_notch',notch),('speaker_ui_carrier_merged',car),('speaker_bushing',bush),('speaker_wires',K(wires))): cq.exporters.export(cq.Workplane().add(o),D+n+'.step')
    if os.path.exists(D+'speaker_window_cut.step'): os.remove(D+'speaker_window_cut.step')
