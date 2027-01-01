"""E50 스피커 선: 부싱 없이 홈에 눌러 막는 판 (생산기술 안, 인증 181·183절 조건부). 시험 합격 전까지 기본은 부싱 (speaker_box.py). python speaker_groove.py"""
import speaker_box as S,cadquery as cq
V,bx,cy,K=S.V,S.bx,S.cy,S.K
ZW=(818.6,821.4); YE=S.YL-S.T; XI,XO=S.X1-S.T,S.X1; GD,GW,RF=1.25,1.4,.3      # 선 높이, 통 뒤 모서리 y39, 홈 깊이 1.25 ±0.05, 폭 1.4 ±0.05
def groove(z):      # 벽 2.0 을 지나는 홈. 바닥 R0.7, 안팎 모서리 R0.3 (선을 누르는 길이 1.4)
    u=lambda x0,x1,g:bx(x0,x1,YE-GD+.7-g,YE+.1,z-.7-g,z+.7+g).fuse(cq.Solid.makeCylinder(.7+g,x1-x0,V(x0,YE-GD+.7,z),V(1,0,0)))
    o=u(XI-.1,XO+.1,0)
    import math
    for k in range(6):      # R0.3 을 작은 계단으로
        a=RF*(1-math.cos(math.pi/2*(k+.5)/6)); w=RF*(1-math.sin(math.pi/2*(k+.5)/6)) 
        o=o.fuse(u(XI-.01,XI+a+.001,w),u(XO-a-.001,XO+.01,w))
    return o.clean()
POST=((445.,815.7),(439.,820.9),(433.,814.8))                         # 통 안 기둥 Ø3, 배플에서 섬
lid0=bx(S.X0,S.X1,YE,S.YL,S.Z0,S.Z1).fuse(bx(S.X0+2.1,S.X1-2.1,YE-1.5,YE+.1,S.Z0+2.1,S.Z1-2.1).cut(bx(S.X0+3.6,S.X1-3.6,0,99,S.Z0+3.6,S.Z1-3.6)))
lid=lid0.cut(bx(440,XI+.05,YE-2,YE,814.5,825.5)).clean()              # 선 자리 안턱을 비움
tub=S.tub.cut(*[groove(z) for z in ZW]).fuse(*[cy(x,z,1.5,S.B+S.T-.1,38.) for x,z in POST]).clean()
def wire(z,e):
    yc=YE-GD+.7
    a=[V(420,32,z-4),V(427,35.5,z-1.5),V(433,36.3,818.3+(z-820)),V(439,36.3,817.4+(z-820)),V(445,37.,819.2+(z-820)),V(449,yc,z)]
    b=[V(455,yc,z),V(462,yc-3+e*.6,813+e*1.2),V(470,30+e,799.5+e),V(478.5+e,23+e,800),V(482.5+e,18.,814)]
    p=[cq.Edge.makeSpline(a,tangents=[V(1,.4,.3),V(1,0,0)]),cq.Edge.makeLine(a[-1],b[0]),cq.Edge.makeSpline(b,tangents=[V(1,0,0),V(0,-1,.3)])]
    return cq.Workplane(cq.Plane(a[0],(0,0,1),(1,.4,.3))).circle(.7).sweep(cq.Workplane().add(cq.Wire.assembleEdges(p))).val(),p[2].Length()
if __name__=='__main__':
    iv=lambda a,b:round(a.intersect(b).Volume(),2); w=[wire(ZW[0],-1.25),wire(ZW[1],1.25)]; W=K([q[0] for q in w]); car=S.imp('ui_carrier_fr')
    print('통',len(tub.Solids()),tub.isValid(),'뚜껑',len(lid.Solids()),lid.isValid(),'통-뚜껑',iv(tub,lid),'스피커-기둥',round(S.spk.distance(K([cy(x,z,1.5,23.2,38) for x,z in POST])),1),'기둥-뚜껑',round(K([cy(x,z,1.5,23.2,38) for x,z in POST]).distance(lid),2))
    print('선-뚜껑 (누름)',iv(W,lid),'선-통',iv(W,tub),'선-받침',iv(W,car),'선-스피커',iv(W,S.spk),'선끼리',iv(w[0][0],w[1][0]),'드라이버 길과',round(K([cy(x,z,3.5,21.9,120) for x,z in S.ears]).distance(W),1),'바깥 길이',[round(q[1]) for q in w],'가장 낮은 z',round(W.BoundingBox().zmin,1))
    for z in ZW: c=bx(451.9,452.1,30,39,z-5,z+5); q=tub.intersect(c); print('홈 단면 빈 넓이',round(.2*10*9/.2-q.Volume()/.2-0,2),'mm2')
    for n,o in(('speaker_tub_groove',tub),('speaker_lid_groove',lid),('speaker_wires_groove',W)): cq.exporters.export(cq.Workplane().add(o),S.D+n+'.step')
