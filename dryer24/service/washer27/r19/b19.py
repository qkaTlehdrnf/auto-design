from sv import *
def bx(q):
    b=q.BoundingBox();return [round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]
P=L('pump')
for h in('hose_sump','hose_drain','hose_emergency'):
    q=P.intersect(L(h));print(h,'펌프와 겹침',[ (round(s.Volume()),bx(s)) for s in q.Solids()],'거리',round(P.distance(L(h)),2), '부피',round(L(h).Volume()))
    hb=L(h)
    for y in range(0,180,20):
        s=hb.intersect(cq.Solid.makeBox(700,4,300,V(0,y,0)))
        if s.Volume()>1:print('   y',y,bx(s))
for x in range(505,665,10):
    s=P.intersect(cq.Solid.makeBox(10,400,300,V(x,0,0)))
    if s.Volume()>1:print('펌프 x',x,bx(s))
skip={'kick_flap','kick_latch_1','kick_latch_2'}
def drv(s,off,l=100,r=4):
    q=S[s];p,a=q['p'],q['ax'];c=cq.Solid.makeCylinder(r,l,V(*[p[i]-a[i]*4 for i in range(3)]),V(*[-t for t in a]))
    return hit(c,set(off)|{s},ALL)
print('작은 판 나사',drv('scr_hatch_1',skip),drv('scr_hatch_2',skip),'펌프 나사',drv('scr_pump_1',skip|{'pump_hatch'}))
h=skip|{'pump_hatch','scr_hatch_1','scr_hatch_2','scr_pump_1','pump','hose_sump','hose_drain','hose_emergency'}
print('펌프 길 (호스 뺌)',[(y,hit(P.translate(V(0,-y,0)),h,ALL)) for y in(5,15,40,80,120,180,250)])
h2=h-{'hose_sump','hose_drain','hose_emergency'}
print('펌프 길 (호스 남김)',[(y,hit(P.translate(V(0,-y,0)),h2,ALL)) for y in(2,5,15,40)])
# 펌프 단 채 조임쇠에 손/집게가 닿는 빈 길: 창 안, Ø8 봉을 앞에서 뒤로
k=skip|{'pump_hatch','scr_hatch_1','scr_hatch_2'}
for nm,T in(('hose_sump',(506,130,86)),('hose_drain',(662,120,75))):
    ok=[]
    for x in range(510,660,6):
        for z in range(50,110,6):
            a=V(x,-60,z);b=V(*T);d=b-a;n=d.Length
            for r in(3,):
                c=cq.Solid.makeCylinder(r,n-12,a,d)
                if not hit(c,k,ALL):ok.append((x,z))
    print(nm,'Ø6 봉이 닿는 창 안 자리',len(ok),ok[:6])
