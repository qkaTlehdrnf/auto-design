"""인증 223-1: 흔들 판이 어느 쪽으로 돌아야 벨트가 팽팽해지는가. 설계 식 (beltpath.loop, d2front.py 593줄) 과 같은 원 셋, 손 식 하나로 따로 확인"""
import sys,math
sys.path.insert(0,'/mnt/project-files/dryer24/hp10/')
from beltpath import loop
HM=(565.,90.);M=(525.,125.);I=(505.,284.3);C=(300.,538.);tb=4.0
def rp(a):
    k,s=math.cos(math.radians(a)),math.sin(math.radians(a));x,z=M[0]-HM[0],M[1]-HM[1];return(HM[0]+x*k-z*s,HM[1]+x*s+z*k)
def L(a):return loop([(C,278+tb/2+.15),(I,-(25+tb/2+.15)),(rp(a),10+tb/2+.15)],n_arc=720)[1]
for a in(-21,-19,-16.6,-10,-5,0,5,7.5,9,12,15,20,25):
    m=rp(a);g=(L(a+.05)-L(a-.05))/.1
    print(f'{a:6.1f}° 모터 ({m[0]:.1f},{m[1]:.1f}) 벨트 길이 {L(a):.1f}  1도에 {g:+.2f} mm  드럼까지 {math.dist(m,C):.1f} 고정 풀리까지 {math.dist(m,I):.1f}  벨트 T0 207 N 이 판을 돌리는 토크 {-207*g*180/math.pi/1000:+.1f} N·m')
print('벨트 2190 ±0.5 %, 늘어남 1 %:',2190*.995,2190,2190*1.005*1.01)
# 미끄럼: 두 줄의 지레 a1 (드럼 쪽), a2 (고정 풀리 쪽) 로 스프링 토크와 맞추고, 한도 비 K 에서 전할 수 있는 줄 힘 차
def arms(a):
    m=rp(a);r=[]
    # 모터에서 나가는 접선의 단위 방향 (벨트 두 줄): loop 의 모터 호 양 끝에서 수치로
    pts=loop([(C,278+tb/2+.15),(I,-(25+tb/2+.15)),(m,10+tb/2+.15)],n_arc=720)[0]
    n=len(pts);on=[i for i in range(n) if abs(math.dist(pts[i],m)-12.15)<1e-3]
    i0,i1=min(on),max(on);e=[(pts[i0],pts[i0-1]),(pts[i1],pts[(i1+1)%n])]
    for p,q in e:
        l=math.dist(p,q);u=((q[0]-p[0])/l,(q[1]-p[1])/l);r.append(-((p[0]-HM[0])*u[1]-(p[1]-HM[1])*u[0]))
    return r
print('각, 지레 mm, 스프링 (18.0 N·m @0°, 률 -7 N·m/rad), 보통/−10 % 에서 K=5 로 전하는 줄 힘 차 N (양 방향), 147 N 에 대한 여유')
for a in(-7.5,0,7.5,12,16.6,19.5):
    x=arms(a);o=[]
    for f in(1,.9):
        t=(16.6-7*math.radians(a))*f*1000
        for hi,lo in((0,1),(1,0)):
            Tl=t/(5*x[hi]+x[lo]);o.append(4*Tl)
    print(a,[round(v,1) for v in x],[round(v) for v in o],[round(v/147,2) for v in o],'정지 장력',round((16.6-7*math.radians(a))*1000/sum(x)))
