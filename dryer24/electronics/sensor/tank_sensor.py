"""물통 가득 센서 동작 높이 오차. 자석은 두 면의 자극을 적분 (Br, 70 °C 에서 -8 %). dz = 자석 가운데 - 센서 높이 (mm). 계산, 측정 아님"""
import numpy as np
from scipy.optimize import brentq
g=(np.arange(12)+.5)/12-.5
def field(P,w,h,t,Br,ax):      # ax 'x': 자화가 센서 쪽 (두께 t 가 x), 'z': 자화가 위아래 (두께 t 가 z). w: y 폭, h: 나머지 변
    B=np.zeros(3)
    for s in (1,-1):
        a,b=np.meshgrid(g*w,g*h)
        Q=np.stack([np.full(a.shape,s*t/2),a,b],-1) if ax=='x' else np.stack([b,a,np.full(a.shape,s*t/2)],-1)
        r=P-Q; B+=(s*Br*(w*h/144)/(4*np.pi)*r/np.linalg.norm(r,axis=-1)[...,None]**3).sum((0,1))
    return B*1000
def bx(dz,gap,kind,Br=1.2*.92):   # gap: 자석 앞면에서 소자까지. 센서는 -x 쪽
    w,h,t=kind['w'],kind['h'],kind['t']; half=t/2 if kind['ax']=='x' else h/2
    return (1 if kind['ax']=='z' else -1)*-field(np.array([-(gap+half),0,-dz]),w,h,t,Br,kind['ax'])[0]
def trip(th,gap,k,br,lo,hi):
    f=lambda z:bx(z,gap,k,1.2*.92*br)-th
    return brentq(f,lo,hi) if f(lo)*f(hi)<0 else np.nan
def q0(f):
    return brentq(f,-7,6) if f(-7)*f(6)<0 else np.nan
K={'옆 자화 10x8x6':dict(w=10,h=8,t=6,ax='x'),'위아래 자화 10x8x6':dict(w=10,h=8,t=6,ax='z')}
for gap in (8,9,10,11,12):
    print(f'== 틈 {gap}')
    k=dict(K['옆 자화 10x8x6']); BX=bx; print(' 옆 자화: 정면',round(bx(0,gap,k),1),'mT; 높이별',[round(bx(z,gap,k),1) for z in (4,8,12,16)])
    # 리드: 켜짐 10~20 AT 등급을 2~4 mT 로, 꺼짐은 켜짐의 0.5~0.9
    for nm,a,b in(('리드 넓은 등급, 꺼짐 1.0~3.2 mT',1.0,3.2),('리드 5 AT 등급, 꺼짐 1.4~2.4',1.4,2.4),('한쪽 극 홀, 꺼짐 1.0~4.0',1.0,4.0)):
        z=[trip(t,gap+d,k,br,0,45) for t in(a,b) for d in(-1,1) for br in(.95,1.05)]; print('  ',nm,'동작 높이',round(min(z),1),'~',round(max(z),1),'폭 ±',round((max(z)-min(z))/2,1))
    k=K['위아래 자화 10x8x6']; s=np.sign(bx(-6,gap,k)); f=lambda z,g=gap,br=1:s*bx(z,g,k,1.2*.92*br)
    print(' 위아래 자화: 쉬는 자리 -13.9 에서',round(f(-13.9),1),' -10',round(f(-10),1),' -3',round(f(-3),1),'mT, 가운데 기울기',round((f(-1)-f(1))/2,2),'mT/mm')
    z=[q0(lambda q:f(q,gap+d,br)-t) for t in(1.0,4.0) for d in(-1,1) for br in(.95,1.05)]; print('   한쪽 극 홀 꺼짐 1.0~4.0: 동작',round(min(z),2),'~',round(max(z),2),'폭 ±',round((max(z)-min(z))/2,2)); print('   켜짐 5 mT 로 돌아오는 높이',[round(q0(lambda q:f(q,gap+d,.95)-5),1) for d in(-1,1)],'쉬는 자리 최악',round(min(f(-13.9,gap+1,.95),f(-14.4,gap+1,.95)),1))
A=dict(sensor=.5,seat=.5,tank_top=.4,mag=.2); J=dict(sensor=.2,seat=.5,tank_top=.4,mag=.2)
for n,D in(('그냥 조립',A),('높이 맞춤 지그',J)): 
    v=np.array(list(D.values())); print(n,'순서 여유에 드는 기계 오차: 모두 나쁨 ±',v.sum().round(1),'제곱합 ±',np.sqrt((v**2).sum()).round(2)); w=np.r_[v,.5,.7]; print('   물 높이로 (플로트 잠김 ±0.5, 제품 기울기 1도 ±0.7 더함): ±',w.sum().round(1),' 제곱합 ±',np.sqrt((w**2).sum()).round(2))
print('플로트 무게 (Ø27.6, 면적 5.98 cm2, 발포 PP 0.35, 자석 7.5): 잠기는 깊이 = 무게 / 면적')
for H in(10,14,18,20):
    for nm,v in(('Ø6x3',.085),('10x8x6',.48)): m=.35*(5.98*H/10-v)+7.5*v; print(f'  높이 {H} 자석 {nm}: {m:.1f} g, 잠김 {m/5.98*10:.1f} mm, 평균 밀도 {m/(5.98*H/10):.2f}; 무게 ±0.3 g = ±{.3/5.98*10:.1f} mm')
print('\n== DRV5021A1 (꺼짐 0.4/1.8/3.0, 켜짐 최대 4.4 mT, -40~125 C). 자석 N35 급 Br 1.2 T: 공차 ±5 %, 5~55 C 로 ±3 %, 세월 -3 %  => 0.89~1.08; 틈 ±0.8')
for w,h,t in((10,8,6),(10,8,8),(12,8,8)):
  for gap in(8,9,10,11):
    k=dict(w=w,h=h,t=t,ax='z'); s=np.sign(bx(-6,gap,k)); f=lambda z,g,b:s*bx(z,g,k,1.2*b)
    z=[q0(lambda q:f(q,gap+d,b)-T) for T in(.4,3.0) for d in(-.8,.8) for b in(.89,1.08)]; n=q0(lambda q:f(q,gap,.98)-1.8)
    r=max(-q0(lambda q:f(q,gap+d,.89)-4.4) for d in(-.8,.8)); m=min(f(x,gap+.8,.89) for x in np.arange(-14.4,-6,.5)) 
    print(f'자석 {w}x{h}x{t} ({w*h*t*.0075:.1f} g) 틈 {gap}: 보통 {n:.2f}, {min(z):.2f}~{max(z):.2f} (보통에서 {min(z)-n:+.2f}/{max(z)-n:+.2f}); 다시 "안 참" 이 되는 높이 늦어도 {-r:.1f}; 쉬는 자리까지 가장 약한 값 {m:.1f} mT')
print('\n== 자석 무게와 오차 견줌, 플로트 Ø26.4 (5.4 cm2)')
for w,h,t in((8,6,5),(10,6,5),(8,8,5),(10,8,5),(10,8,6)):
  for gap in(7,8,9,10,11):
    k=dict(w=w,h=h,t=t,ax='z'); s=np.sign(bx(-6,gap,k)); f=lambda z,g,b:s*bx(z,g,k,1.2*b)
    z=[q0(lambda q:f(q,gap+d,b)-T) for T in(.4,3.0) for d in(-.8,.8) for b in(.89,1.08)]; n=q0(lambda q:f(q,gap,.98)-1.8); mm=w*h*t*.0075; v=w*h*t/1000
    H=[H for H in np.arange(6,24,1) if (mm+.35*(5.4*H/10-v))/5.4*10<=H-3][0]; M=mm+.35*(5.4*H/10-v)
    print(f'{w}x{h}x{t} {mm:.1f} g 틈 {gap}: {min(z)-n:+.2f}/{max(z)-n:+.2f}, 켜짐 여유 {min(f(x,gap+.8,.89) for x in np.arange(-15.3,-6,.5)):.1f} mT (4.4 필요), 플로트 높이 {H:.0f} 이상, 무게 {M:.1f} g, 잠김 {M/5.4*10:.1f}')
print('\n== 기준 자석 지그로 맞춘 뒤 (센서마다의 켜짐 값, 자리, 보통 틈이 없어짐). 남는 것: 플로트 자석 0.89~1.08, 틈 ±0.8, 센서 온도 변화 ±0.5 mT (가정)')
k=dict(w=10,h=8,t=6,ax='z')
for gap in (8,9,10,11,12):
    s=np.sign(bx(-6,gap,k)); f=lambda z,g,b:s*bx(z,g,k,1.2*b); lo=hi=0
    for T in (.4,1.8,3.0):
        r=q0(lambda q:f(q,gap,1.)-T)
        for d in(-.8,.8):
            for b in(.89,1.08):
                for e in(-.5,.5):
                    v=q0(lambda q:f(q,gap+d,b)-max(T+e,.1))-r; lo=min(lo,v); hi=max(hi,v)
    print(f'틈 {gap}: {lo:+.2f}/{hi:+.2f}')
for nm,sen,pos in(('지그 전',.51,.2),('지그 뒤',.31,.1)):
    v=np.array([sen,pos,.5,.4,.2]); w=np.r_[v,.5,.7]; print(nm,'순서 모두 나쁨 %.1f 제곱합 %.2f | 물 높이 %.1f, %.2f'%(v.sum(),(v**2).sum()**.5,w.sum(),(w**2).sum()**.5))
