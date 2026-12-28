# 걸쇠: 두 장이 옆으로 벌어지며 통 바닥 홈 옆면을 미는 방식. 마찰 mu, 비탈 a
import math
E=193000.
for a in(30,45):
    for mu in(.15,.2,.25):
        T=math.tan(math.radians(a)); p=(T-mu)/(1+mu*T); r=(T+mu)/(1-mu*T); print('비탈',a,'마찰',mu,'당김/누름',round(p,2),'빼기/누름',round(r,2),'빼기÷당김',round(r/p,2))
L,b=40.,5.
for t in(.5,.6,.7):
    k=E*b*t**3/(4*L**3)
    for pre in(2.,3.):
        n0,n1=k*pre,k*(pre+6); T=1.;mu=.2;p=(T-mu)/(1+mu);r=(T+mu)/(1-mu); print('두께',t,'강성',round(k,2),'예압 mm',pre,'누름 N',round(n0,1),round(n1,1),'당김 (두 장) N 끝/처음',round(2*n0*p,1),round(2*n1*p,1),'빼기 N 처음/최대',round(2*n0*r,1),round(2*n1*r,1),'응력 MPa',round(1.5*E*t*(pre+6)/L**2))
print('밑에서 미는 한 장: 5~8 N 당김에 필요한 누름 N',[round(q/((math.tan(math.radians(30))-.2)/(1+.2*math.tan(math.radians(30)))),0) for q in(5,8)],'빈 통 뒤쪽 무게 약 6 N')
