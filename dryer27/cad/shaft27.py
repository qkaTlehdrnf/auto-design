"""27인치 벨트 장력·축 힘·스프링 (QA 2027-01-02 09:28 물음). 손 계산.
두 줄은 나란함 (감김 181도). 흔들 판 균형: (T1+T2) a = M(각) ± 모터 토크 (방향에 따라 더하거나 뺌); T1-T2 = 모터 토크 / 10 mm"""
import math
E=206000.; A={-13:.0512,0:.0479,13:.0428}; r=.010; n=42.8*32.1; y=469.3; yb=500.; sp=125.
Kt=2.16; I=2.65; err=1.035          # 센 찬 모터, 공장 전수 확인 ±3.5 %
Tmax=Kt*I/math.sqrt(2)*err; Tneed=2.84; R=math.exp(.512*math.radians(181.4)); q=(R+1)/2/(R-1)
W=lambda d:math.pi*d**3/32
def spring(d,od,N,M13,nm):
    D=od-d; k=E*d**4/(64*D*N)/1000; C=D/d; Ki=(4*C*C-C-1)/(4*C*(C-1)); M={t:M13+k*math.radians(13-t) for t in A}; tn=M[-13]/k/2/math.pi
    print("\n== %s: Ø%.1f, 바깥 %g, %g바퀴, 률 %.1f N·m/rad, 돌림힘 +13/0/-13도 %.1f / %.1f / %.1f N·m, 응력 %.0f MPa, 감긴 길이 %.1f (자리 74), 감긴 안지름 %.1f (심봉 23)"%(nm,d,od,N,k,M[13],M[0],M[-13],M[-13]*1000/W(d)*Ki,(N+1+tn)*d,D*N/(N+tn)-d))
    for t,a in A.items():
        T0=M[t]/a/2; T1=(M[t]+Tmax)/a/2+Tmax/r/2; T2=(M[t]-Tmax)/a/2-Tmax/r/2; F=(M[t]+Tmax)/a; L=lambda f:(12700/f)**3*1e6/60/n
        ok=((M[t]*.93-Tneed)/a/2)/(q*Tneed/r)
        B=2*math.sin(math.radians(111.8/2)); dB=(T1-max(T2,0))*B
        print("%+3d도: 가만히 줄 %.0f N, 축 %.0f; 센 모터 기동 팽팽한 줄 %.0f (x1.1 = %.0f), 축 %.0f; 미끄럼 여유 (스프링 7 %% 늘어짐, 나쁜 방향, 2.84 N·m, 지수 0.512) %.2f; 6204 %.0f 시간 (전장 1.4배); 받침 판 4.5 기동 %.0f, 오가는 폭 %.0f MPa"%(t,T0,2*T0,T1,1.1*T1,F,ok,L(1.4*2*T0),T1*B*(483.5-y)/2/(36*4.5**2/6),dB*(483.5-y)/2/(36*4.5**2/6)))
print("센 모터 %.2f N·m, 줄 힘 차 %.0f; 미끄럼 지수 0.512 에서 비 %.2f"%(Tmax,Tmax/r,R))
spring(8,40,9,51-46*math.radians(26),"지금")
spring(7,40,9,22.6,"낮춘 안")
spring(7,40,9,24.8,"정한 안 (늘어난 벨트 290 N)")
if __name__=="__main__":
    I_=5.4+27.02*7.85e-3; J=I_*(.052**2+.045**2)
    for EA in(2500,10000):
        for k in(46,26): print("고유 진동 EA",EA,"률",k,"%.1f, 추 0.52 kg %.1f Hz"%tuple(math.sqrt((4*EA*10/2.477*.05**2+k)/J/w)/2/math.pi for w in(1,1.14)))
    print("\n##### 전장 09:35: 늘어난 벨트에서 315 N 이상 (준비만, CAD 에는 안 넣음)")
    spring(7,40,9,27.0,"가"); spring(7.5,40,8.5,27.0,"나")
