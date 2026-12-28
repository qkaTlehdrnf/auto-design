"""압축기 느린 과부하를 두 칩과 따로 끊는 하드웨어 안 비교 (전장 12-26). 계산이며 측정 아님. 전류는 꼭지 A."""
import math
VB=380.
def ph(P,Ke,f): return .9*P/(math.sqrt(3)*Ke*f*.06)*math.sqrt(2)      # 정상 상전류 꼭지 (comp10cc.py 와 같은 식)
print("1) 버스 평균 전류로 가를 수 있나 (구속은 선간 2~3 ohm, 상 1.0~1.5 ohm)")
for f,P in ((35,262),(45,378),(55,505),(66,605)): print(f"  정상 {f} rps: 버스 {P/.97/VB:.2f} A, 상 꼭지 Ke30 {ph(P,30,f):.2f} / Ke45 {ph(P,45,f):.2f}")
for I in (3.8,5,6.4,9): print(f"  구속, 상 꼭지 {I} A: 버스 {1.5*I*I*1.0/VB:.2f}~{1.5*I*I*1.5/VB:.2f} A")
print("2) 상전류로 볼 때, 멈춘 각도에 따라 보이는 크기 (벡터 크기 대비 최소)")
an=[math.radians(d/2) for d in range(720)]
c=lambda a:[math.cos(a-k*2*math.pi/3) for k in range(3)]
pos=min(max(c(a)) for a in an); both=min(max(abs(x) for x in c(a)) for a in an); print(f"  한 방향만 봄 {pos:.3f}, 양방향 {both:.3f}")
print("3) 문턱: 정상 최대 (72 rps 최대 부하 Ke30 에서 2.7 A 실효) 보다 낮은 쪽이 10 % 이상 위. 공차 +-10 %")
Rph=1.5; spec=4.5**2*3.0                                               # 공급사 요구: 정지 직류 4.5 A 120분, 선간 3 ohm
for Ke in (30,35,40,45,55):
    n=2.7*30/Ke*math.sqrt(2); lo=1.10*n; nom=lo/.9; hi=nom*1.1; I=hi/both; W=1.5*I*I*Rph
    print(f"  Ke {Ke}: 정상 {n:.2f}, 문턱 {lo:.2f}/{nom:.2f}/{hi:.2f}, 못 잡는 가장 큰 구속 전류 {I:.2f} A = {W:.0f} W (정지 요구 {spec:.0f} W) {'합격' if W<=spec else '넘음'}")
print("4) 시간: 기동 8 s 보다 길고, 구리만 데워진다고 봐도 안전 (구리 0.5 kg 가정)")
t0=20.; tl,th=t0*.65,t0*1.35
for I in (6.4,9.0):
    W=1.5*I*I*Rph; print(f"  {tl:.0f}~{th:.0f} s, {I} A {W:.0f} W: 최악 {W*th/(.5*385):.0f} K 오름")
print("5) 권선 예열 (직류) 과 겹치지 않게: 예열은 40 W 와 4.5 A 중 작은 쪽. 문턱 아래쪽은 예열보다 10 % 위")
AMB=43.
for RL in (2.0,2.5,3.0):
    Rp=RL/2; Iv=min(4.5,math.sqrt(40/(1.5*Rp)))
    for nm,k in (('한 상 +I, 두 상 -I/2 (지금)',1.0),('두 상만, 셋째 상 0',math.sqrt(3)/2)):
        lo=max(1.10*Iv*k,1.10*2.7*math.sqrt(2)*30/45); nom=lo/.9; hi=nom*1.1; I=hi/both; W=1.5*I*I*Rp
        w=AMB+W*(27/40+.4)                                             # 몸통 40 W 에 최대 27 K, 권선-몸통 0.4 K/W (preheat.md 의 가정)
        print(f"  선간 {RL} ohm, {nm}: 예열 벡터 {Iv:.2f}, 가장 큰 상 {Iv*k:.2f}, 문턱 {lo:.2f}/{nom:.2f}/{hi:.2f}, 못 잡는 구속 {I:.2f} A {W:.0f} W, 권선 {w:.0f} C {'합격' if w<=150 else '한도 넘음'}")
print("6) 문턱을 하나로 고정했을 때, 가장 나쁜 견본 (+10 %) 과 각도 (/0.866) 의 못 잡는 구속. 권선 한도 155 C")
for nom in (5.5,5.15):
    I=nom*1.1/both
    print(f"  문턱 {nom}: 상 꼭지 {nom*1.1:.2f}, 벡터 {I:.2f} A: "+", ".join(f"{RL} ohm {1.5*I*I*RL/2:.0f} W {AMB+1.5*I*I*RL/2*(27/40+.4):.0f} C" for RL in (2.0,2.5,2.8,3.0))+f"; QA 조건 4.95 A 는 3 ohm 에서 {1.5*4.95**2*1.5:.0f} W {AMB+1.5*4.95**2*1.5*(27/40+.4):.0f} C")
print("7) 채택안: 예열 4.0 A, 느린 문턱 4.9 A 하나 (선간 2~3 ohm 모두), 몸통 온도 비교기 115 +/-3 C")
nom=4.9; I=nom*1.1/both
for RL in (2.0,2.5,3.0):
    W=1.5*I*I*RL/2; print(f"  {RL} ohm: 못 잡는 구속 벡터 {I:.2f} A {W:.0f} W, 몸통 {AMB+W*27/40:.0f}, 권선 {AMB+W*(27/40+.4):.0f} C; 예열 {min(40,1.5*16*RL/2):.0f} W; 방열이 나빠도 몸통 118 에서 끊으면 권선 {118+.4*W:.0f}, 143 (QA 140 +3) 이면 {143+.4*W:.0f}; 권선-몸통이 0.6 K/W 면 {118+.6*W:.0f}")
print(f"  문턱 {nom*.9:.2f}/{nom}/{nom*1.1:.2f}, 예열 4.0 x1.1 = 4.40, 정상 최대 3.82 x1.1 = 4.20")
