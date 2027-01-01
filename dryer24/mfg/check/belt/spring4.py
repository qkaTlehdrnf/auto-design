"""넷째 판: 지레 (벨트 길이 기울기), 걸기 여유, 비틀림 스프링의 률·응력, 풀리 받침 나사 마찰"""
import sign as s,math
s.HM=(575.,140.);f=lambda t:s.length(s.rt(s.MOT,t))[0]
lev=lambda t:(f(t+.5)-f(t-.5))/math.radians(1)/2
print('길이',{t:round(f(t),1) for t in(-14.5,-13,0,13,14.5)},'지레',{t:round(lev(t),1) for t in(-14.5,-13,0,13,14.5)})
k0=s.DF;P=(550.,282.)
def rt(p,t):
    c,q=math.cos(math.radians(t)),math.sin(math.radians(t));return(P[0]+(p[0]-P[0])*c-(p[1]-P[1])*q,P[1]+(p[0]-P[0])*q+(p[1]-P[1])*c)
for pin in(-13,-14,-14.5):
    o=[]
    for d in(0,25): s.DF=rt(k0,d);o.append(round(2178*.995-f(pin),1))
    print('핀',pin,'가장 짧은 벨트 여유 올림/내림',o)
s.DF=k0
def spr(d,D,N):
    I=math.pi*d**4/64;k=206000*I/(math.pi*D*N)/1000;C=D/d;Ki=(4*C*C-C-1)/(4*C*(C-1));return k,lambda M:Ki*32*M*1000/(math.pi*d**3)
for d,D,N in((7,31,5.1),(7,31,9),(7,31,10),(6.5,31.5,10),(6.3,31.7,10),(7,31,35)):
    k,sg=spr(d,D,N);Mp=2*207*lev(13)/1000;Mm=Mp+k*math.radians(26);T=Mm*1000/2/lev(-13)
    print(f'선 Ø{d} 평균 {D} 감김 {N}: 률 {k:.1f} N·m/rad, +13 에서 T0 207 (M {Mp:.1f}) 이면 -13 에서 M {Mm:.1f}, T0 {T:.0f}, 축 {2*T:.0f} N, 응력 {sg(Mm):.0f} MPa, 길이 {N*d*1.03+d:.0f}')
for M in(20.8,23.9): print('그림대로',M,round(spr(7,31,5.1)[1](M)))
print('--- 자리 72 mm 안')
for d,D,N in((6.5,31.5,9),(6.5,31,10),(7,31,8.5)):
    k,sg=spr(d,D,N);Mp=2*207*lev(13)/1000;Mm=Mp+k*math.radians(26);T=Mm*500/lev(-13);print(d,D,N,round(k,1),'M',round(Mp,1),round(Mm,1),'T0',round(T),'축',round(2*T),'응력',round(sg(Mm)),'길이',round((N+1)*d*1.02))
# 받침판 창 왼쪽 살 19x3 에 걸리는 풀리 힘: 힘은 판에서 13 mm 앞
F=530.;ux,uz=-.42,-.91
for w in(19,37):
    Mo=F*.91*13;W=w*9/6;I=w*27/12;print('창 옆 살 폭 합',w,'앞뒤 굽힘',round(Mo/W),'MPa, 기울기',round(math.degrees(Mo*28/(206000*I)),2),'도 (28 mm 구간만)')
# 나사 둘 마찰: 3.0 N·m
for T in(2.7,3.0):
    P=T/(.2*.005);print('조임',T,'누름',round(P),'마찰 0.12~0.15',round(2*P*.12),round(2*P*.15),'왼 나사 몫 530*45/64=',round(530*45/64),'한 나사 마찰',round(P*.12),round(P*.15))
print('귀 밑동',[(w,round(223*72/(3*w*w/6))) for w in(12,24)])
