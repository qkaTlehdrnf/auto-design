"""생산 지그 3종 CAD (제품 좌표계: X 폭, Y 깊이(앞0), Z 높이, mm). 실행: python3 jigs.py -> cad/*.step, *.stl"""
import math, json
from build123d import *
C=(300.,538.)      # 드럼 축 (10 kg)
D=(300.,530.)      # 문·앞 칸막이 구멍 중심
def bx(x0,x1,y0,y1,z0,z1): return Pos((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)*Box(x1-x0,y1-y0,z1-z0)
def cy(axis,r,a,b,p):
    L=b-a; m=(a+b)/2
    if axis=='x': return Pos(m,p[0],p[1])*Rot(0,90,0)*Cylinder(r,L)
    if axis=='y': return Pos(p[0],m,p[1])*Rot(90,0,0)*Cylinder(r,L)
    return Pos(p[0],p[1],m)*Cylinder(r,L)
def radial(shape,ang):   # +x 방향으로 만든 것을 드럼 축 둘레로 돌림 (xz 평면, ang 는 +x 에서 +z 쪽)
    return Pos(C[0],0,C[1])*Rot(0,-ang,0)*shape
def radialD(shape,ang): return Pos(D[0],0,D[1])*Rot(0,-ang,0)*shape
S={}
# ---------------- J1 드럼 삽입 지그 (제품 앞에서 Y 로 움직임). 부품을 이동 묶음별로 나눔
beam=bx(260,340,-570,500,498,578)-bx(265,335,-571,501,503,573)
S['J1_beam']=beam
PADA=(90,210,330)
def heads(rpad):
    out=[]
    for y in (180,470):
        out.append(cy('y',62,y-32,y+32,C)-bx(259.8,340.2,y-40,y+40,497.8,578.2))
        for a in PADA:
            body=bx(52,160,y-20,y+20,-20,20); rod=cy('x',8,150,rpad-10,(y,0))
            pad=(cy('y',rpad,y-22,y+22,(0,0))-cy('y',rpad-12,y-23,y+23,(0,0)))&(Rot(0,0,0)*bx(0,400,y-22,y+22,-55,55))
            out+= [radial(body,a),radial(rod,a),radial(pad,a)]
    r=out[0]
    for o in out[1:]: r=r+o
    return r
S['J1_heads_open']=heads(277.0); S['J1_heads_closed']=heads(177.0)
# 앞 칸막이 받침 미끄럼대: 보 위를 미끄러짐, 자석 3개 (앞 칸막이 최종 자리 기준 y)
car=bx(248,352,-60,30,486,590)-bx(259.5,340.5,-61,31,497.5,578.5)
ring=cy('y',232,18,30,D)-cy('y',205,17,31,D)
car=car+ring
MAG=(20,100,160)
for a in MAG:
    car=car+radialD(bx(50,210,18,30,-12,12),a)+radialD(cy('y',15,30,59.8,(217,0)),a)
S['J1_carriage']=car-bx(259.5,340.5,-61,61,497.5,578.5)
col=bx(230,370,-710,-570,-560,648)+bx(100,500,-1000,-300+0,-600,-560)
for x in (120,460): col=col+bx(x,x+20,-1000,-300,-620,-600)
S['J1_cart']=col
S['J1_rail']=bx(80,520,-1750,-260,-650,-620)
# ---------------- J2 작업 받침 (바닥판 아래)
PADS=[(60,110,19.9),(430,110,19.9),(520,100,17.9),(60,520,19.9),(540,520,19.9),(300,60,19.9),(300,320,19.9)]
pl=bx(-60,660,-60,707,-50,-30)
pl=pl-bx(135,205,563,633,-51,-29)                       # 송풍기 다리 나사 창 (170,598)
for (x,y) in ((40,40),(560,40),(40,606),(560,606)): pl=pl-cy('z',30,-51,-29,(x,y))   # 조절 다리 돌리는 자리
for (x,y,z) in PADS: pl=pl+cy('z',16,-31,z,(x,y))
S['J2_pallet']=pl
PIN=[(60,330),(560,440)]   # 10 kg: 전기함이 y290 까지 커져 40 뒤로
pn=None
for (x,y) in PIN:
    q=cy('z',14,-31,17,(x,y))+cy('z',4.9,16,30,(x,y)); pn=q if pn is None else pn+q
S['J2_pins']=pn
S['J2_turntable']=cy('z',260,-110,-75,(300,320))+cy('z',180,-76,-49,(300,320))
# ---------------- J3 밀봉 히트펌프 모듈 들기 지그 (15 kg, 무게중심 457,210)
f=bx(120,590,190,230,470,510)+bx(120,160,60,440,470,500)+bx(560,590,60,440,470,500)+cy('z',12,505,560,(457,210))
S['J3_frame']=f
hk=None
for (x,y,sx) in ((144,90,1),(144,420,1)):               # 모듈 왼쪽 벽 들기 귀 (x138~150, 밑면 z211) : 바깥에서 아래로 걸림
    q=bx(x-15,x-8,y-12,y+12,205,472)+bx(x-15,x+4,y-12,y+12,205,210.8); hk=q if hk is None else hk+q
S['J3_hooks_left']=hk
rp=(589,74); sp=240                                      # 받침판 앞 스터드, 등뼈 구멍 (요청)
S['J3_hooks_right']=cy('z',6.5,26,480,rp)-cy('z',4.1,20,46,rp)+bx(570,600,62,86,440,480)
S['J3_spine_arm']=bx(573,581,sp-12,sp+12,50,480)+cy('x',5,580,590,(sp,60))
if __name__=='__main__':
    info={}
    for n,s in S.items():
        s.label=n; export_step(s,f'cad/{n}.step'); export_stl(s,f'cad/{n}.stl',tolerance=.3,angular_tolerance=.3)
        info[n]=dict(vol_cm3=round(s.volume/1000,1),solids=len(s.solids()),bb=[round(v,1) for v in (*s.bounding_box().min,*s.bounding_box().max)])
        print(n,info[n],flush=True)
    json.dump(info,open('cad/info.json','w'),indent=1)
