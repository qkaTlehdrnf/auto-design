"""북미 Warm 31 °C 를 무엇으로 맞추나: 들어가는 물의 섞인 온도 대 통 안 물 온도. 더운 물 몫과 EER (RMC 0.34, spin_rmc.eer). 손 셈."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import spin_rmc as s
for tc,th,n in ((15.6,51,'미국 시험'),(5,50,'겨울 집'),(25,50,'여름 집')):
    f=(31-tc)/(th-tc); q=[]
    for lb in s.L:
        m=lb/2.2046; w=(1.7*m+3.7)*4.186
        for k in (0,.5,1): q.append((w+1.4*m+k*18.1)*(31-tc)/(w*(th-tc)))   # k: 통 (9 kg 강 + 8 kg 수지) 이 데워지는 몫
    a=[sum(q[i+j]/2 for j in (0,3)) for i in range(3)]
    print(f'{n}: 섞인 물 31 °C {f:.2f}; 통 안 물 31 °C {[round(x,2) for x in a]}; 비율 50 % 고정이면 섞인 물 {tc+.5*(th-tc):.0f} °C',('EER',s.eer(34,.14+.49*f),[s.eer(34,.14+.49*x) for x in a]) if n=='미국 시험' else '')
