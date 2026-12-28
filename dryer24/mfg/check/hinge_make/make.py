# 경첩 두 부품 제조법 비교 (v14). 어림: 형강 2.2 $/kg, 파쇠 0.3, 수량 연 14,800 x 5년
import trimesh,numpy as np
from shapely.geometry import box
D='/mnt/project-files/dryer24/design/step_d2_v14/'
def L(n): return trimesh.load(D+n+'.stl')
def sec(m,z):
    s=m.section([0,0,1],[0,0,z]); p,T=s.to_2D(); return sum(q.area+sum(__import__('shapely').Polygon(i).area for i in q.interiors) for q in p.polygons_full)
f,d=L('hinge_fixed'),L('hinge_door')
af=sec(f,530); aw=4*(519.3-440)+np.pi*5.7**2; ash=4*(519.3-475)+np.pi*5.7**2
for n,a,l,net in(('고정 팔 형강',af,172,f.volume),('문 판 형강 그대로 (폭 91)',aw,344,d.volume),('문 판 짧게 (폭 56, 길이 170)',ash,170,None)):
    g=a*(l+4)*7.85e-6; w=net*7.85e-6 if net else 4*40*165*7.85e-6*.85+2*26*np.pi*(5.7**2-9)*7.85e-6
    print(n,'단면 mm2',round(a),'소재 kg',round(g,3),'완성 kg',round(w,3),'버림 %',round(100*(1-w/g)),'소재비 $',round(g*2.2-(g-w)*.3,2),'연 톤',round(g*14.8,1))
M=(15*.463+3.6*.23)*9.81
print('모멘트 Nm',round(M,1),'마디 짝힘 N (간격 84)',round(M/.084),{s:round(M/(s/1000)) for s in(130,300)})
for n in('door_ring','hinge_door','hinge_tap_1'): print(n,L(n).bounds.round(1).tolist())
# 문 판 나사 구멍 자리
s=d.section([0,1,0],[0,-26,0])
for e in s.discrete:
    c=e.mean(0); r=np.ptp(e,axis=0)
    if max(r)<9: print('구멍',c.round(1),r.round(1))
