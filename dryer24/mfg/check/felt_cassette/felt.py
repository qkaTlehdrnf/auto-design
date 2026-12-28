import math
# 앞/뒤: 기준 힘, 한쪽 느슨 이동, 조이는 이동 (지금 값 4.4~12.6 / 5.0~12.2, 1.5 N/mm)
k0=1.5;F0=9.5
for n,lo,hi in(('앞',4.4,12.6),('뒤',5.0,12.2)):
    dl=(F0-lo)/k0; dh=(hi-F0)/k0
    for k in(1.5,.8,.6):
        for keep in(3,lo):
            F=keep+dl*k; print(n,'강성',k,'가장 느슨',keep,'기준',round(F,1),'가장 조임',round(F+dh*k,1),'눌림',round(F/k,1),'자유 높이',round(7+F/k,1))
A=2*math.pi*.2545*.015; print('접촉압 N→Pa',{f:round(f/A) for f in(3,4.4,5,7.3,9.5)})
for F in(9.5,8.1,7.25,5.6): print(F,'두 실 마찰 W (μ0.3, r.256, 46.3rpm)',round(2*F*.3*.256*46.3*2*math.pi/60,1),'성능 12.5 W 비례 줄어듦',round(12.5*(1-F/9.5),1),'전기 /0.75',round(12.5*(1-F/9.5)/.75,1))
