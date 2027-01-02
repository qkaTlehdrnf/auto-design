"""물통 6n (2027-01-02): 6l 바닥에 딸깍 혹 자리 홈. 홈 천장 z695.8, 뒤는 발 비탈 (30도) 을 0.4 뒤로 옮겨 그대로 이음, 앞·옆은 비탈. 안쪽 바닥을 같은 만큼 올려 살 1.8 이상."""
import cadquery as cq,math
from cadquery import Vector as V
P='/mnt/project-files/dryer24/design/step_tank/';i=lambda n:cq.importers.importStep(n).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
L=lambda s,y=0,z=0,x=0:s.moved(cq.Location(V(x,y,z)))
ex=lambda p,x0,x1:cq.Workplane('YZ',origin=(x0,0,0)).polyline(p).close().extrude(x1-x0).val()
b=i(P+'tank_body_6l.step');w=i(P+'tank_water_6l.step')
SH=.4;r=lambda z:540.9+SH+(695-z)*1.7      # 홈 안의 발 비탈: 높이 z 에서 y
# 홈: 생산기술 꼴 (x29~43, 앞 y534.2 -> 535.0, 안쪽 바닥 z697.8 을 앞으로). 다른 것 하나: 비탈을 0.4 뒤로 (그대로 이으면 혹 뒤 모서리 y540.4 에서 695.29 라 0.11 겹침)
prof=[(534.2,695),(535,695.8),(r(695.8),695.8),(r(694),694),(r(694),693),(534.2,693)]
side=cq.Workplane('XZ',origin=(0,530,0)).polyline([(28.5,695),(29,695.8),(43,695.8),(43.5,695),(43.5,693),(28.5,693)]).close().extrude(-20).val()
cut=ex(prof,28,44).intersect(side)
pad=ex([(532,696.8),(533.5,697.8),(540.3,697.8),(540.3,696.5),(532,696.5)],27.5,44.5)
b6=b.fuse(pad).cut(cut).clean()
try:      # 천장과 비탈, 앞·옆 모서리 R0.3
    q=cq.Workplane(obj=b6).edges(cq.selectors.BoxSelector((28,534,695.7),(44,540.6,695.9))).fillet(.3).val();assert q.isValid() and len(q.Solids())==1;b6=q;FIL=True
except Exception as e: FIL=repr(e)
w6=max(w.cut(pad).Solids(),key=lambda s:s.Volume())
if __name__=='__main__':
    print('R0.3',FIL);print('6n',b6.isValid(),len(b6.Solids()),'통 mm3',round(b6.Volume()-b.Volume(),1),'물 mm3',round(w6.Volume()-w.Volume(),1),w6.isValid(),'통·물 겹침',round(b6.intersect(w6).Volume(),3))
    f=lambda q,x,y:[(round(s.BoundingBox().zmin,2),round(s.BoundingBox().zmax,2)) for s in q.intersect(B(x,x+.02,y,y+.02,685,712)).Solids()][:2]
    for x in(28.9,36,43.2): print(' x',x,[(y,f(b6,x,y)) for y in(533,535,536.5,538,540,540.2,540.5,541,541.5,542.5,543.5)])
    # 혹 (생산기술 overflow_groove_0102.md: 위 z695.4, 평면 y538.4~540.4, 앞 20도, 뒤 50도)
    t=lambda a:math.tan(math.radians(a));h=ex([(538.4-2.4/t(20),693),(538.4,695.4),(540.4,695.4),(540.4+2.4/t(50),693)],30,42)
    v=lambda q,d=0,z=0,x=0:round(L(q,-d,z,x).intersect(h).Volume(),2)
    print('제자리 겹침 6l',v(b),'6n',v(b6),'가장 좁은 틈',round(b6.distance(h),2))
    print('오차: 통 0.4 내려앉음',v(b6,0,-.4),'좌우 ±0.5',v(b6,0,0,.5),v(b6,0,0,-.5),'내려앉음+좌우 0.5',v(b6,0,-.4,.5),'더 밀어 넣음 0.5·1.0·1.3',[v(b6,-d) for d in(.5,1,1.3)])
    lane=lambda q:q.intersect(B(27,46,520,556,690,699));bb={'6l':lane(b),'6n':lane(b6)}
    def dn(q,d,z=0):      # 혹이 눌려야 하는 높이
        lo,hi=0.,3.
        if L(q,-d,z).intersect(h).Volume()<1e-4: return 0
        while hi-lo>.02:
            m=(lo+hi)/2;lo,hi=(m,hi) if L(q,-d,z+m).intersect(h).Volume()>1e-4 else (lo,m)
        return round(hi,2)
    for n,q in bb.items(): print(n,'당긴 거리마다 혹이 눌리는 높이',[(d,dn(q,d)) for d in(0,.2,.3,.4,.5,.6,.8,1,1.5,2,2.5,3,5,10,15,17)])
    hs=i('/mnt/project-files/dryer24/hp10/qa_inputs/tank_overflow_0102b/tank_housing.step').cut(B(28,44,531,543,693,696))
    print('하우징 (옛 혹 뺌) 겹침',[(d,round(L(b6,-d).intersect(hs).Volume(),2)) for d in(0,50,189)])
    env=b.fuse(w);print('옛 겉 밖으로 나온 mm3',round(b6.cut(env).Volume(),3))
    for n,s in(('body',b6),('water',w6)): cq.exporters.export(cq.Workplane(s),P+f'tank_{n}_6n.step')
