"""12차 (01-01 13:35, 생산기술 groove_fit.py): 걸림 이 두 줄 0.10 (y18.6·20.2, 완만한 쪽이 꼬리 끝), 바깥 살 1.2, 깊이 받침 뒤 덧살.
11차 (01-01 12:40, 생산기술: 겹쳐 쏘기로는 받침·안내 살이 혀 뒤를 가림): 앞 혀를 따로 찍은 한 몸 TPE 고리로. 카세트 앞 둘레에 앞으로 열린 홈 (폭 1.6, 깊이 7.5) 을 두고 고리의 꼬리를 꽂음.
   걸림 턱 몇 군데로 잡는 띠는 버림: 혀가 미는 힘 약 6 N/m 에 무른 띠가 턱 사이에서 앞으로 휘어 나옴 (17 mm 마다 잡아야 함). 혀는 머리에서 바로 나와 옆·위 26도, 아래 폭 2.0·R6·27도 (뿌리 y14.4).
10차 (01-01 12:10, 생산기술·성능 25 mm2): 발 옆·위 폭 2.5·R8·28도, 아래는 그대로 (폭 1.5·R10·30도). 둘째 조각 (시제품 금형에서 갈아 끼움) 아래 폭 2.0·R6·28도 = BOT2.
9차 (01-01 10:50): 앞 혀 발 기울기 옆·위 28도, 아래 30도 (혀가 막는 턱 0.8 바깥면에서 휨), 아래 뿌리 y14.8·끝 y20.0. 재료 마찰 0.5 이하.
7차 (01-01 10시): 금형에서 못 빠지던 세 곳 (생산기술 fix6_edits), 앞 혀 끝에 폭 1.5 의 발.
6차 (01-01 09시): 생산기술 여섯 곳 (안내 살 넷, 앞 혀 y20.5, 고리 앞 턱 끊음 + 발 한 줄, 혀 막는 턱, 가는 "2", 앞 테 아래 메움).
필터 2 (바닥) 3차. 덮개 뒤라 앞판을 22 뒤로 물리고 손잡이만 앞으로 냄 = 위로 빠지는 코어에 안 걸림.
5차 (01-01): 앞 혀 (방 공기) 는 하우징 테 앞면 y18.5 에 눌려 닿음. 끝이 바깥·뒤를 봐서 방 쪽 압력이 테에 누르고, 뺄 때는 떨어지기만 함.
깊이는 받침 여섯 개가 정함 (흡입 약 7.5 N 을 받음). 뒤 혀 (스펀지를 넘는 바람) 는 한 몸 TPE 고리로 테 안쪽을 미끄러짐."""
import cadquery as cq,os,math
from filter_marks import text,P,D,SX,plates,box
V=cq.Vector; cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
A0,A1,B0,B1=164.,436.,45.,242.; YF,YR=25.5,138.7       # 필터 바깥
RIM=(159.,441.,40.,246.5)                               # 하우징 테 안쪽 (위는 천장 그대로)
MY,GY,KX=15.,22.5,200.                                  # 홈 입구, 홈 바닥, 막이 자리
def rr(q,r,y0,y1): return cq.Workplane().add(box(q[0],q[1],y0,y1,q[2],q[3])).edges('|Y').fillet(r).val()
OUT=(A0,A1,B0,B1); INN=(A0+2,A1-2,B0+2,B1-2)
OF,YA=3.3,14.                                          # 앞 테 구멍 = 필터 바깥 + 3.3, 앞 혀 뿌리 y
def w(q,e,y,R):      # 필터 바깥에서 e 넓힌 둘레 (모서리 R+e)
    return cq.Workplane('XZ',origin=((q[0]+q[1])/2,y,(q[2]+q[3])/2)).sketch().rect(q[1]-q[0]+2*e,q[3]-q[2]+2*e).vertices().fillet(R+e).finalize().extrude(.001).faces('<Y').wires().val()
grow=lambda q,e:(q[0]-e,q[1]+e,q[2]-e,q[3]+e)
ST=[('x',164.,-1,88.),('x',164.,-1,198.),('x',436.,1,88.),('x',436.,1,198.),('z',45.,-1,240.),('z',45.,-1,360.)]
GD=[(a,g,z) for a,g in((164.,-1),(436.,1)) for z in(110.,176.)]      # 옆 안내 살 z
def tab(k,a,sg,c,p,hw):      # p = [(바깥으로, y)...] 를 폭 2hw 로
    o=cq.Workplane('XY',origin=(0,0,c-hw)).polyline([(a+sg*u,y) for u,y in p]).close().extrude(2*hw) if k=='x' else cq.Workplane('YZ',origin=(c-hw,0,0)).polyline([(y,a+sg*u) for u,y in p]).close().extrude(2*hw)
    return o.val()
def cassette():      # 모서리 R8 (안 R6)
    s=rr(OUT,8,YF-2,YR).cut(rr(INN,6,YF,YR+1)).cut(box(A0-1,A1+1,YF,122,234,B1+1))
    o=cq.importers.importStep(P+'plinth_filter_cassette.step').val(); s=s.fuse(o.intersect(box(165,435,122,124,46,240)).fuse(box(165,435,122,124,239.9,241)).intersect(rr((165,435,46,241.5),7,121,125)))
    
    SNAP=cq.Solid.makeLoft([w(OUT,-.3,135.8,8),w(OUT,-.8,136.8,8)],True).cut(rr(INN,6,135,138)).intersect(cq.Compound.makeCompound([box(x-11,x+11,135,138,z-20,z+20) for x in(222,300,378) for z in(45,242)]+[box(x-9,x+9,135,138,128,158) for x in(164,436)]))      # 고리 뒤 턱 0.5
    wl=rr(OUT,8,MY,YF).cut(rr(grow(OUT,-4.),4.,MY-1,YF+1)).cut(rr(grow(OUT,-1.2),6.8,MY-1,GY).cut(rr(grow(OUT,-2.8),5.2,MY-2,GY+1))).fuse(box(KX-4,KX+4,MY+1.5,GY+.1,B0+1.1,B0+2.9))      # 바깥 살 1.2, 홈 1.6 (금형 날은 한쪽 0.5도 비탈, 입구 1.73), 안 살 1.2, 아래 한 곳 (x KX) 에 거꾸로 못 끼우는 막이
    s=s.fuse(wl,*[tab(k,a,g,c,[(-.5,15.5),(0,15.5 if k=="x" else 15.84),(q,15.5+1.134*q if k=="x" else 15.84+1.267*q),(q,18.4),(-.5,18.4)],5) for k,a,g,c in ST for q in((2.5,) if k=='x' else (1.8,))],*[tab(k,a,g,c,[(-.5,18.3),(1.2 if k=='x' else .6,18.3),(1.2 if k=='x' else .6,22.5),(-.5,22.5)],4) for k,a,g,c in ST])      # 깊이 받침: 자유 혀와 0.3, 뒤 덧살 (하우징 테와 0.3)
    s=s.cut(rr(grow(OUT,1),9,130.5,139).cut(rr(grow(OUT,-.8),7.2,130,140))).fuse(SNAP)      # 고리 자리: 바깥면을 0.8 들인 계단이 고리를 멈춤 (벽 1.2)
    s=s.fuse(*[tab('x',a,g,z,[(-1,16.9),(.8,16.9),(3,19),(3,22),(2,23),(-1,23)],4) for a,g,z in GD])      # 옆 안내 살: 테 구멍과 틈 0.3
    # 혀 뒤를 막던 턱 0.8 은 지움 (고리를 따로 찍음)
    h=cq.Workplane().add(box(280,320,1.5,YF-1,95,195)).edges('<Y').fillet(.9).val().cut(cq.Workplane().add(box(282.2,317.8,0,YF-2,97.2,192.8)).edges('|Y').fillet(1.5).val())      # 손잡이: 앞이 트인 상자 (앞둘레 벽 때문에 위로 빼는 코어를 못 씀)
    s=s.fuse(h,*[box(282,318,2.5,YF-1,z-.8,z+.8) for z in(121,169)])
    for k in range(-15,16):
        for a,b in((279.5,280.5),(319.5,320.5)): s=s.fuse(box(a,b,4,YF-2,145+3*k-.6,145+3*k+.6))
    s=s.fuse(two())
    for x in SX: s=s.fuse(cy(x,228,8,.5,YF-1)).cut(cy(x,228,6,0,1.1),cy(x,228,4,1.9,YF-2))
    for x in SX: s=s.fuse(cy(x,228,6.5,1.1,1.95)).cut(cy(x,228,4,1,YF-2))
    for x,sg in((166,1),(434,-1)):      # 스펀지 턱 1.2, 양쪽 45도
        for z in(75,143,211): s=s.fuse(cq.Workplane('XY',origin=(0,0,z-5)).polyline([(x-sg*.5,136),(x,136),(x+sg*1.2,137.2),(x+sg*1.2,137.4),(x,138.6),(x-sg*.5,138.6)]).close().extrude(10).val())
    for x in SX: s=s.fuse(box(x-3,x+3,16.9,116,44.05,45.5))      # 뒤는 모듈 바닥의 턱 (y107~109.5, z44) 위에 얹힘
    return s.clean()
def two(h=21.5,y0=2.,y1=24.,b0=2.1,b1=2.5):      # 획이 고른 "2": 앞 2.1, 뿌리 2.5 (비탈 한쪽 0.5도), 앞벽에서 바로 섬
    def sk(b):
        R=6.2; cz=145+h/2-R-b/2; zb=145-h/2+b/2; a=math.radians(-38); e=(R*math.cos(a),cz+R*math.sin(a)); g=(-R-.3,zb)
        arc=[(R*math.cos(math.radians(t)),cz+R*math.sin(math.radians(t))) for t in range(172,-39,-6)]
        P_=arc+[g,(R+.8,zb)]; c=lambda x,z:cq.Workplane('XZ',origin=(300+x,0,z)).circle(b/2).extrude(-.02).val()
        return P_
    from shapely.geometry import LineString
    f=lambda b,y:cq.Workplane('XZ',origin=(300,y,0)).polyline(list(LineString(sk(2.4)).buffer(b/2,quad_segs=3,join_style='round').exterior.coords)[:-1]).close()
    n=6; o=None      # 0.03 계단 여섯이면 비탈 1도와 같음 (금형은 매끈한 비탈)
    for i in range(n):
        a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; q=f(b0+(b1-b0)*(i+1)/n,a).extrude(-(b-a+.2)).val(); o=q if o is None else o.fuse(q)
    return o
CF=.8                   # 모서리 겹침 (곧은 곳 1.5 보다 작게: 모서리에서 혀가 줄어들며 우는 것을 막음)
def lip(ya,rim,free=0.,R=13):        # 혀 두께 약 0.8. free=0 눌린 모양, 1.5 자유 모양 (한쪽 겹침 1.5)
    r=lambda q,y,c:cq.Workplane('XZ',origin=((q[0]+q[1])/2,y,(q[2]+q[3])/2)).sketch().rect(q[1]-q[0],q[3]-q[2]).vertices().fillet(c).finalize().extrude(.001).faces('<Y').wires().val()
    e=(rim[0]-free,rim[1]+free,rim[2]-free,rim[3]+free)
    f=cq.Solid.makeLoft([r(OUT,ya,8),r(e,ya-6,R+free+(max(free-CF,0)/.414))],True)
    return f.cut(f.translate(V(0,-1.1,0))).cut(rr(OUT,8,0,200))
def ringsec(side,bot):      # 단면 (바깥으로 e, y) 를 필터 둘레로 돌림: 곧은 곳은 뽑고 모서리는 돌림. 아래 모서리 둘은 옆 단면에서 아래 단면으로 이어 감
    o=[];cx=(A0+8,A1-8);cz=(B0+8,B1-8)
    def wr(p,x,z,a): c,s_=math.cos(a),math.sin(a); return cq.Wire.makePolygon([V(x+c*(8+e),y,z+s_*(8+e)) for e,y in p],close=True)
    ex=lambda p,x,z,a,d:cq.Solid.extrudeLinear(wr(p,x,z,a),[],V(*d))
    o+=[ex(side,cx[1],cz[0],0,(0,0,cz[1]-cz[0])),ex(side,cx[0],cz[0],math.pi,(0,0,cz[1]-cz[0])),ex(side,cx[0],cz[1],math.pi/2,(cx[1]-cx[0],0,0)),ex(bot,cx[0],cz[0],-math.pi/2,(cx[1]-cx[0],0,0))]
    mix=lambda t:[(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t) for a,b in zip(side,bot)]; n=8; sm=lambda t:t*t*(3-2*t)
    for x,z,a0,a1,bt in((cx[1],cz[1],0,math.pi/2,0),(cx[0],cz[1],math.pi/2,math.pi,0),(cx[1],cz[0],0,-math.pi/2,1),(cx[0],cz[0],math.pi,1.5*math.pi,1)):
        for k in range(n): o.append(cq.Solid.makeLoft([wr(mix(sm(q/n)*bt),x,z,a0+(a1-a0)*q/n) for q in(k,k+1)],True))
    return o[0].fuse(*o[1:])
def face(free=0.,b2=False):      # 앞 혀. 끝의 발: 폭 2.0 (아래 1.5), 두께 0.7, 볼록 R10. 자유 모양에서 옆·위 28도, 아래 30도 미리 기울여, 눌려 혀가 돌면 테 앞면과 나란해짐 (끝 기울기는 현 15도의 약 1.5배까지 돌 수 있어 그 사이)
    def prof(E,Y,b,tilt,R,YA=YA):      # E,Y 발 바깥 끝, b 폭
        t=math.radians(tilt); sg=[b*k/6 for k in range(7)]; bow=lambda u:(b*b/4-(u-b/2)**2)/2/R
        back=[(E-u*math.cos(t)-bow(u)*math.sin(t)*-1*0,Y-u*math.sin(t)+bow(u)) for u in sg]; pad=back+[(e_,y_-.7) for e_,y_ in back[::-1]]
        m=back[4][0]+.0; k=(Y-.15-YA)/E; eb=m-.15; st=[(-.3,YA-.3*k),(-.3,MY-.1),(0,MY),(.05,YA+.95+.05*k),(eb,min(YA+.95+k*eb,back[4][1]-.03)),(eb,min(YA+k*eb,back[4][1]-.69))]
        return pad,st
    S,Bt=(prof(5.6,20.5,2.5,26,8.),prof(4.3,20.,2.,27,6.,14.4)) if free else (prof(6.7,18.40,2.5,0,8.),prof(5.4,18.417,2.,0,6.,14.4))
    f=ringsec(S[0],Bt[0]).fuse(ringsec(S[1],Bt[1]))
    hd=[(-4.,YA-.8),(-.2,YA-.8),(0,YA-.3),(0,MY),(-4.,MY)]                      # 머리 1.8: 홈 두 살의 끝에 얹힘
    tg=[(-2.7,MY-.1),(-1.3,MY-.1)]; d=.1 if free else -.005                      # 꼬리 1.4 + 걸림 이 두 줄 (자유 모양 홈 벽보다 한쪽 0.10 큼)
    R_=[p for y in(18.6,20.2) for p in((-1.3,y-.4),(-1.2+d,y),(-1.3,y+.6))]+[(-1.5,21.3),(-2.5,21.3)]
    L_=[p for y in(20.2,18.6) for p in((-2.7,y+.6),(-2.8-d,y),(-2.7,y-.4))]
    tl=[tg[0],tg[1]]+R_+L_; tl=ringsec(tl,tl).cut(box(KX-4.5,KX+4.5,MY+1.,30,B0,B0+4))
    f=f.fuse(ringsec(hd,hd),tl).clean()
    return max(f.Solids(),key=lambda o:o.Volume())
def lips(free=0.,b2=False):      # 앞: 2색 사출. 뒤: 한 몸 TPE 고리 (띠 1.2 + 혀) 를 뒤에서 끼움
    band=rr((A0-1.2,A1+1.2,B0-1.2,B1+1.2),9.2,131,135.7).cut(rr(grow(OUT,-.8),7.2,130,139)); return [face(free,b2),lip(132.,RIM,free).fuse(band).clean()]
def ribs():      # 하우징 테. 앞: 판 y18.5~20.5 (앞면이 실 자리) + 뒤 28도 비탈, 뒤: ㄱ자. z233.5 위는 윗하우징, 이음은 6 겹침 턱
    g=cq.importers.importStep(P+'module_seal_gasket.step').val(); gs=[g.translate(V(*d)) for d in((0,0,0),(.5,0,0),(-.5,0,0),(0,0,-.5))]
    f=box(152.5,452.5,18.5,20.5,35.5,249.5).cut(rr(grow(OUT,OF),8+OF,18,21))
    b=cq.Solid.makeLoft([w(OUT,OF+2,20.5,8),w(OUT,9,27.5,8)],True).cut(cq.Solid.makeLoft([w(OUT,OF,20.5,8),w(OUT,7,27.5,8)],True)).intersect(box(152.5,452.5,20.5,27.5,36,246.5))
    sill=cq.Workplane('YZ',origin=(152.5,0,0)).polyline([(18.5,39.5),(18.5,42.5),(20.5,42.5),(30.5,41.),(35,37.6),(35,35.5),(30.5,35.5),(30.5,39.5)]).close().extrude(300).val()      # 아래: 고압선 덮개 (윗면 z38.5) 위 1.0 에서 끝나고 뒤쪽 턱으로 바닥에 이어짐, 속 참
    low=box(150,455,18,30.5,34,39.5); f=f.cut(low); 
    f=f.fuse(b.cut(low),*[tab(k,a,g_,c,[(u,18.5),(4.5,18.5),(4.5,20.5),(u,20.5)],6) for k,a,g_,c in ST for u in((1.5,) if k=='x' else (.9,))])
    f=f.fuse(sill)
    h=box(152.5,452.5,125,131,35.5,246.5).cut(rr(RIM,13,124,132)); h=h.cut(box(152,453,127,132,34.5,247).cut(rr(grow(RIM,2),15,126,133))).fuse(box(166,434,127,131,35.5,38.5)).cut(box(173,427,124,132,240,247))
    lo=lambda o:o.intersect(box(150,455,0,200,30,233.5)); up=lambda o:o.intersect(box(150,455,0,200,233.5,250))
    lap=[box(a,b_,20.6,22.1,227.5,233.5).fuse(box(a,b_,20.,22.1,233.5,236)) for a,b_ in((152.7,155.2),(449.8,452.3))]
    F0=lo(f).cut(*[box(a-1,b_+1,20.5,22.2,227.4,234) for a,b_ in((152.7,155.2),(449.8,452.3))]).fuse(*[box(x-3,x+3,26,30.5,40,44) for x in SX]).cut(*gs)
    return [F0,up(f).fuse(*lap).cut(*gs),lo(h).cut(*gs),up(h).cut(*gs)]
keep=lambda:cq.Compound.makeCompound([box(152.5,452.5,11,18.5,38.7,249.5),box(152.5,452.5,18.5,29.99,38.7,246.5),box(152.5,452.5,29.9,35,35.99,246.5),box(152.5,452.5,124.9,131.1,36,246.5)])      # 설계가 모듈 하우징에서 먼저 비울 자리 (그다음 테를 붙임)
sponge=lambda:rr(INN,6,124,139)
if __name__=='__main__':
    c=cassette(); L=lips(); R=ribs(); LF=lips(1.5); print('덩어리',len(c.Solids()),c.isValid(),'무게 g',round(c.Volume()*1.05e-3),'혀',[len(l.Solids()) for l in L],'테 조각',len(R),'혀~테 겹침',[round(l.intersect(cq.Compound.makeCompound(R)).Volume(),2) for l in L])
    E=lambda s,n:cq.exporters.export(cq.Workplane().add(s),D+n)
    E(c,'plinth_filter_cassette_mark2.step');E(cq.Compound.makeCompound(L),'filter2_lips.step');E(cq.Compound.makeCompound(LF),'filter2_lips_free.step');E(cq.Compound.makeCompound(R),'filter2_housing_ribs.step');E(sponge(),'filter2_sponge.step');E(keep(),'filter2_housing_keepout.step')
    for n,s in(('f2',c),('f2l',cq.Compound.makeCompound(L))): cq.exporters.export(cq.Workplane().add(s),os.path.expanduser(f'~/work/{n}.stl'),tolerance=.03,angularTolerance=.1)
