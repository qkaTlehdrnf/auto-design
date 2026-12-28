# 앞 방 물높이: 유입 q (mL/s), 홈 n개 (폭 8, z36~42), 바닥 1도, 송풍기 끔 (공기 도움 없음). 뒤 방은 안 참 (펌프가 이김) 가정
import math
def out(h,n,dp=0):          # h mm (z36 위), 0.1 mm 씩 더함
    s=0;k=60
    H=min(h,6)
    for i in range(k):
        z=(i+.5)*H/k; s+=.6*math.sqrt(2*9.81*((h-z)/1000)+2*dp/1000)*(8e-3)*(H/k/1000)
    return s*n*1e6
def vol(h):                 # y107~297, x 153~452, 왼쪽이 낮음
    return sum(max(0,h-(i+.5)*math.tan(math.radians(1))) for i in range(299))*190/1000
print('홈 유량 mL/s (둘)',{h:(round(out(h,2),1),round(out(h,2,60),1)) for h in(4,6,8)},'앞 방 mL',{h:round(vol(h)) for h in(4,6,8)})
for n in(2,1,0):
    for q in(3,10,15,20,30):
        V=t=0;h=0
        while t<600 and h<8:
            while vol(h)<V and h<8: h+=.02
            while h>0 and vol(h)>V+1: h-=.02
            V=max(0,V+(q-out(h,n)*(h>0))*.5); t+=.5
        print(f'홈 {n} 유입 {q}:', f'z44 넘침 {t:.0f}초, {q*t:.0f} mL' if h>=8 else f'z {36+h:.1f} 에서 멈춤')
