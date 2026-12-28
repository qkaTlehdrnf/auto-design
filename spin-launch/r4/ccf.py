"""제어 전원 상실률 어림. 채널 12개(앞뒤 6개씩), 각자 배터리/인버터/전원선/센서. 실행 python3 ccf.py
고장률: INL/EXT-21-65055(원전 부품 평균, 1/h). 썰매(140 g, 펄스 전력)의 자료가 없어 환경 배율 E를 1~1000으로 훑음.
공통 원인 비율 beta: IEC 61508 점검표 0.5~10%, SINTEF A26922 현장 자료 11~20%. 공통 원인은 노출된 채널을 모두 끈다고 봄(안전 쪽)."""
from math import comb
import json
L=dict(인버터=3.49e-6,배터리=4.05e-7,직류선=7.13e-7,센서=8.4e-7);lam=sum(L.values())
T=200/3600;TB=122/3600;NEED=1.1e-4;o=[]
print('채널 고장률 %.2e /h'%lam)
def pk(k,q): return 2*sum(comb(6,j)*q**j*(1-q)**(6-j) for j in range(k,7))   # 어느 한 자리에서 k개 이상
for E in(1,10,100,1000):
    l=lam*E;q=l*(T+TB)
    for b in(.01,.05,.15):
        all_=b*l                                     # 전체를 한 번에 끄는 공통 원인 /h
        o.append(dict(E=E,beta=b,독립3개_발사당=pk(3,q),공통_시간당=all_,공통_발사당=all_*(T+TB),목표_만족=all_<NEED))
        print({k:(v if isinstance(v,bool) else float('%.2g'%v)) for k,v in o[-1].items()})
print('허용 beta*E =',NEED/lam)
json.dump(o,open('ccf.json','w'),ensure_ascii=False,indent=1)
