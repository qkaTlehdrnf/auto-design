"""6차 (01-01 09시): 생산기술 여섯 곳 (안내 살 넷, 앞 혀 y20.5, 고리 앞 턱 끊음 + 발 한 줄, 혀 막는 턱, 가는 "2", 앞 테 아래 메움).
필터 2 (바닥) 3차. 덮개 뒤라 앞판을 22 뒤로 물리고 손잡이만 앞으로 냄 = 위로 빠지는 코어에 안 걸림.
5차 (01-01): 앞 혀 (방 공기) 는 하우징 테 앞면 y18.5 에 눌려 닿음. 끝이 바깥·뒤를 봐서 방 쪽 압력이 테에 누르고, 뺄 때는 떨어지기만 함.
깊이는 받침 여섯 개가 정함 (흡입 약 7.5 N 을 받음). 뒤 혀 (스펀지를 넘는 바람) 는 한 몸 TPE 고리로 테 안쪽을 미끄러짐."""
import cadquery as cq,os,math
from filter_marks import text,P,D,SX,plates,box
V=cq.Vector; cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
A0,A1,B0,B1=164.,436.,45.,242.; YF,YR=25.5,138.7       # 필터 바깥
RIM=(159.,441.,40.,246.5)                               # 하우징 테 안쪽 (위는 천장 그대로)
def rr(q,r,y0,y1): return cq.Workplane().add(box(q[0],q[1],y0,y1,q[2],q[3])).edges('|Y').fillet(r).val()
OUT=(A0,A1,B0,B1); INN=(A0+2,A1-2,B0+2,B1-1.5)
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
    
    t=cq.Workplane('XZ',origin=(300,135.8,143.5)).sketch().rect(272,197).vertices().fillet(8).finalize().extrude(-.001).faces('>Y').wires().val(); t2=cq.Workplane('XZ',origin=(300,136.3,143.5)).sketch().rect(273,198).vertices().fillet(8.5).finalize().extrude(-.001).faces('>Y').wires().val()
    s=s.fuse(cq.Solid.makeLoft([t2,t.translate(V(0,1,0))],True).cut(rr(OUT,8,135,138)).intersect(cq.Compound.makeCompound([box(x-11,x+11,135,138,z-20,z+20) for x in(222,300,378) for z in(45,242)]+[box(x-9,x+9,135,138,128,158) for x in(164,436)])))      # 뒤 고리의 뒤 턱 0.5, 45도, 여덟 토막
    s=s.fuse(rr(OUT,8,YA-.8,YF-1).cut(rr(INN,6,YA-1,YF)),*[tab(k,a,g,c,[(-1,15.2),(0,15.2),(2.9,18.4),(-1,18.4)],5) for k,a,g,c in ST])      # 앞 둘레 벽과 깊이 받침
    s=s.fuse(rr((A0-.8,A1+.8,B0-.8,B1+.8),8.8,128.4,129.8).cut(rr(OUT,8,128,130),*[box(a-2,a+2,128,130,c-7,c+7) for k,a,g,c in ST if k=='x'],*[box(a-2,a+2,128,130,z-6,z+6) for a,g,z in GD],*[box(c-7,c+7,128,130,43,45) for k,a,g,c in ST if k=='z'],*[box(x-5,x+5,128,130,43,45) for x in SX]))
    s=s.fuse(*[tab('x',a,g,z,[(-1,19),(3,19),(3,22),(2,23),(-1,23)],4) for a,g,z in GD])      # 옆 안내 살: 테 구멍과 틈 0.3
    s=s.fuse(rr(grow(OUT,.8),8.8,15,17).cut(rr(OUT,8,14,18)))      # 혀 뒤를 막는 금형이 닿는 턱 0.8      # 고리 앞 멈춤 0.8      # 뒤 고리 (실) 가 앞으로만 끼고 안 빠지게 하는 턱 0.8
    h=cq.Workplane().add(box(280,320,1.5,YF-1,95,195)).edges('<Y').fillet(.9).val().cut(cq.Workplane().add(box(282.2,317.8,0,YF-2,97.2,192.8)).edges('|Y').fillet(1.5).val())      # 손잡이: 앞이 트인 상자 (앞둘레 벽 때문에 위로 빼는 코어를 못 씀)
    s=s.fuse(h,*[box(282,318,2.5,YF-1,z-.8,z+.8) for z in(121,169)])
    for k in range(-15,16):
        for a,b in((279.5,280.5),(319.5,320.5)): s=s.fuse(box(a,b,4,YF-2,145+3*k-.6,145+3*k+.6))
    s=s.cut(box(282.2,317.8,14.3,YF+.1,121.8,168.2)).fuse(box(281,319,12.5,14.3,120.5,169.5))      # "2" 뒤는 필터 속에서 파낸 주머니 (살 1.8): 속 찬 두꺼운 살이 없음
    s=s.fuse(two())
    for x in SX: s=s.fuse(cy(x,228,8,.5,YF-1)).cut(cy(x,228,6,0,1.1),cy(x,228,5,1.9,YF-2))
    for x in SX: s=s.fuse(cy(x,228,6.5,1.1,1.95)).cut(cy(x,228,4,1,YF-2))
    for x,sg in((166,1),(434,-1)):      # 스펀지 턱 1.2, 양쪽 45도
        for z in(75,143,211): s=s.fuse(cq.Workplane('XY',origin=(0,0,z-5)).polyline([(x-sg*.5,136),(x,136),(x+sg*1.2,137.2),(x+sg*1.2,137.4),(x,138.6),(x-sg*.5,138.6)]).close().extrude(10).val())
    for x in SX: s=s.fuse(box(x-3,x+3,26,116,44.05,45.5))      # 뒤는 모듈 바닥의 턱 (y107~109.5, z44) 위에 얹힘
    return s.clean()
def two(h=21.5,y0=2.,y1=13.,b0=2.08,b1=2.46):      # 획이 고른 "2": 앞 2.1, 뿌리 2.5 (비탈 1도)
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
def face(free=0.):      # 앞 혀 0.7: 자유 모양 끝 y20.5, 눌린 모양 끝 y18.5
    g_=1.3; f=cq.Solid.makeLoft([w(OUT,0,YA,8),w((A0,A1,B0+g_,B1),5.6 if free else 6.7,20.5 if free else 18.5,8)],True); return f.cut(f.translate(V(0,1.0,0))).cut(rr(OUT,8,0,200)).cut(rr(grow(OUT,.8),8.8,15,17)).clean()
def lips(free=0.):      # 앞: 2색 사출. 뒤: 한 몸 TPE 고리 (띠 1.2 + 혀) 를 뒤에서 끼움
    band=rr((A0-1.2,A1+1.2,B0-1.2,B1+1.2),9.2,131,135.7).cut(rr(OUT,8,130,139)); return [face(free),lip(132.,RIM,free).fuse(band).clean()]
def ribs():      # 하우징 테. 앞: 판 y18.5~20.5 (앞면이 실 자리) + 뒤 28도 비탈, 뒤: ㄱ자. z233.5 위는 윗하우징, 이음은 6 겹침 턱
    g=cq.importers.importStep(P+'module_seal_gasket.step').val(); gs=[g.translate(V(*d)) for d in((0,0,0),(.5,0,0),(-.5,0,0),(0,0,-.5))]
    f=box(152.5,452.5,18.5,20.5,35.5,249.5).cut(rr(grow(OUT,OF),8+OF,18,21))
    b=cq.Solid.makeLoft([w(OUT,OF+2,20.5,8),w(OUT,9,27.5,8)],True).cut(cq.Solid.makeLoft([w(OUT,OF,20.5,8),w(OUT,7,27.5,8)],True)).intersect(box(152.5,452.5,20.5,27.5,36,246.5))
    sill=cq.Workplane('YZ',origin=(152.5,0,0)).polyline([(18.5,39.5),(18.5,42.5),(20.5,42.5),(30.5,41.),(35,37.6),(35,35.5),(30.5,35.5),(30.5,39.5)]).close().extrude(300).val()      # 아래: 고압선 덮개 (윗면 z38.5) 위 1.0 에서 끝나고 뒤쪽 턱으로 바닥에 이어짐, 속 참
    low=box(150,455,18,30.5,34,39.5); f=f.cut(low); 
    f=f.fuse(b.cut(low),*[tab(k,a,g_,c,[(2.0,18.5),(4.5,18.5),(4.5,20.5),(2.0,20.5)],6) for k,a,g_,c in ST])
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
