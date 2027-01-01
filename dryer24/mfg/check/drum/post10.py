"""집게 기둥과 막대의 틈, 나사 공구, 덮개 내리는 길"""
from legs10 import *
sk=('capillary_cap','capillary_tube','drum_lifters_x3')
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
print('기둥',near(bx(501,525,278,288,25,200),30,sk));print('막대',near(bx(480,545,288,310,192,200),30,sk))
for x,y in((476,276),(540,276),(476,334)): print('공구',x,y,near(cq.Solid.makeCylinder(4.5,500,V(x,y,27),V(0,0,1)),12,sk)[:3])
cap=S['capillary_cap'][0].cut(bx(480,550,280,293,200,400)).translate(V(0,0,-214))
for a,t in(('기둥',bx(501,525,278,288,25,200)),('공구 476,334',cq.Solid.makeCylinder(4.5,500,V(476,334,27),V(0,0,1))),('공구 540,276',cq.Solid.makeCylinder(4.5,500,V(540,276,27),V(0,0,1))),('증발기 다리 폼',tube([(485,302,48),(485,302,240)],14)),('입구 다리',tube([(541,306,262),(541,306,92)],2))): print('덮개 ~',a,round(cap.distance(t),1))
