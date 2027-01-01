"""필터 2 (바닥) 3차. 덮개 뒤라 앞판을 22 뒤로 물리고 손잡이만 앞으로 냄 = 위로 빠지는 코어에 안 걸림.
둘레 혀 실 두 줄: 앞 (방 공기), 뒤 (스펀지를 넘는 바람). 혀는 필터에 붙고 끝이 앞·바깥을 봄 = 끼울 때 눕고 바람에 눌림."""
import cadquery as cq,os,math
from filter_marks import text,P,D,SX,plates,box
V=cq.Vector; cy=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
A0,A1,B0,B1=164.,436.,45.,242.; YF,YR=25.5,140.       # 필터 바깥
RIM=(159.,441.,40.,246.5)                               # 하우징 테 안쪽 (위는 천장 그대로)
def rr(q,r,y0,y1): return cq.Workplane().add(box(q[0],q[1],y0,y1,q[2],q[3])).edges('|Y').fillet(r).val()
OUT=(A0,A1,B0,B1); INN=(A0+2,A1-2,B0+2,B1-1.5)
def cassette():      # 모서리 R8 (안 R6)
    s=rr(OUT,8,YF-2,YR).cut(rr(INN,6,YF,YR+1)).cut(box(A0-1,A1+1,YF,122,234,B1+1))
    o=cq.importers.importStep(P+'plinth_filter_cassette.step').val(); s=s.fuse(o.intersect(box(165,435,122,124,46,240)).fuse(box(165,435,122,124,239.9,241)).intersect(rr((165,435,46,241.5),7,121,125)))
    s=s.fuse(rr((A0-.8,A1+.8,B0-.8,B1+.8),8.8,135.8,136.8).cut(rr(OUT,8,135,138)))      # 뒤 고리 (실) 가 앞으로만 끼고 안 빠지게 하는 턱 0.8
    h=cq.Workplane().add(box(280,320,1.5,YF-1,95,195)).edges('<Y').fillet(1.5).val(); s=s.fuse(h).cut(box(282,318,3.5,YF-2,97,250))
    for k in range(-15,16):
        for a,b in((279.5,280.5),(319.5,320.5)): s=s.fuse(box(a,b,4,YF-2,145+3*k-.6,145+3*k+.6))
    s=s.cut(box(282,318,3.5,YF-2,97,250),box(286,314,1,2,134.5,155.5))
    t,k=text('2',1); s=s.fuse(t.transformGeometry(cq.Matrix([[16*k,0,0,300],[0,1,0,1.5],[0,0,16*k,145]])).intersect(box(280,320,1.5,2.05,125,165)))
    for x in SX: s=s.fuse(cy(x,228,8,.5,YF-1)).cut(cy(x,228,6,0,1.1),cy(x,228,5,1.9,YF-2))
    for x in SX: s=s.fuse(cy(x,228,6.5,1.1,1.95)).cut(cy(x,228,4,1,YF-2))
    for x,sg in((166,1),(434,-1)):      # 스펀지 턱 1.2, 양쪽 45도
        for z in(75,143,211): s=s.fuse(cq.Workplane('XY',origin=(0,0,z-5)).polyline([(x-sg*.5,137),(x,137),(x+sg*1.2,138.2),(x+sg*1.2,138.4),(x,139.6),(x-sg*.5,139.6)]).close().extrude(10).val())
    for x in SX: s=s.fuse(box(x-3,x+3,26,32,44.05,45.5),box(x-3,x+3,105,116,44.05,45.5))      # 뒤는 모듈 바닥의 턱 (y107~109.5, z44) 위에 얹힘
    return s.clean()
def lip(ya,rim,free=0.):        # 혀 두께 약 0.8. free=0 눌린 모양, 1.5 자유 모양 (한쪽 겹침 1.5)
    r=lambda q,y,c:cq.Workplane('XZ',origin=((q[0]+q[1])/2,y,(q[2]+q[3])/2)).sketch().rect(q[1]-q[0],q[3]-q[2]).vertices().fillet(c).finalize().extrude(.001).faces('<Y').wires().val()
    e=(rim[0]-free,rim[1]+free,rim[2]-free,rim[3]+free)
    f=cq.Solid.makeLoft([r(OUT,ya,8),r(e,ya-6,13+free)],True)
    return f.cut(f.translate(V(0,-1.1,0))).cut(rr(OUT,8,0,200))
RF=(159.,441.,41.5,246.5)
def lips(free=0.):      # 앞: 2색 사출. 뒤: 한 몸 TPE 고리 (띠 1.2 + 혀) 를 뒤에서 끼움
    band=rr((A0-1.2,A1+1.2,B0-1.2,B1+1.2),9.2,131,135.7).cut(rr(OUT,8,130,139)); return [lip(YF,RF,free),lip(132.,RIM,free).fuse(band).clean()]
def ribs():             # 하우징 테: 안쪽 판 2.0 + 앞쪽 살 2.0 (ㄱ자, 위아래로 빠짐), 모서리 R13. 윗모서리 (z233.5 위) 는 윗하우징에
    g=cq.importers.importStep(P+'module_seal_gasket.step').val(); gs=[g.translate(V(*d)) for d in((0,0,0),(.5,0,0),(-.5,0,0),(0,0,-.5))]; q=[]
    for a,rim,z0 in((18.5,RF,41.),(125.,RIM,35.5)):
        f=box(152.5,452.5,a,a+6,z0,246.5).cut(rr(rim,13,a-1,a+7)); f=f.cut(box(152,453,a+2,a+7,z0-1,247).cut(rr((rim[0]-2,rim[1]+2,rim[2]-2,rim[3]+2),15,a+1,a+8)))
        f=f.cut(box(173,427,a-1,a+7,240,247)).cut(*gs)
        q+=f.intersect(box(150,455,0,200,30,233.5)).Solids()+f.intersect(box(150,455,0,200,233.5,247)).Solids()
    return q+[box(x-3,x+3,26,30.5,41,44) for x in SX]
sponge=lambda:rr(INN,6,124,YR)
if __name__=='__main__':
    c=cassette(); L=lips(); R=ribs(); LF=lips(1.5); print('덩어리',len(c.Solids()),c.isValid(),'무게 g',round(c.Volume()*1.05e-3),'혀',[len(l.Solids()) for l in L],'테 조각',len(R),'혀~테 겹침',[round(l.intersect(cq.Compound.makeCompound(R)).Volume(),2) for l in L])
    E=lambda s,n:cq.exporters.export(cq.Workplane().add(s),D+n)
    E(c,'plinth_filter_cassette_mark2.step');E(cq.Compound.makeCompound(L),'filter2_lips.step');E(cq.Compound.makeCompound(LF),'filter2_lips_free.step');E(cq.Compound.makeCompound(R),'filter2_housing_ribs.step');E(sponge(),'filter2_sponge.step')
    for n,s in(('f2',c),('f2l',cq.Compound.makeCompound(L))): cq.exporters.export(cq.Workplane().add(s),os.path.expanduser(f'~/work/{n}.stl'),tolerance=.03,angularTolerance=.1)
