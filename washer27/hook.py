"""문 걸쇠 손 계산 (인증 12절: 바깥쪽 550 N; 물 281 N + 고객 200 N; 나사 하나 풀림에도 물 + 200 N). 강판 3.0, 나사 x101.5 강판 테 M4 탭"""
import math,json
off=101.5-93; t=3.0; o={}; F=550
o['발 굽힘 MPa (폭 24.8 - 구멍 둘)']=F*(101.5-94.5)/((24.8-8.8)*t*t/6); o['선 판 당김 MPa (창 옆 4.6 x 3)']=F/(4.6*t); M=F*5/8; o['창 끝 다리 굽힘 MPa (깊이 4)']=M/(t*4*4/6)
heel=105.2-101.5; R=F*off/heel; o['나사 하나 N (550, 둘)']=(F+R)/2
Fw=481; o['나사 하나만 남았을 때 N (481)']=Fw+Fw*math.hypot(off,9)/math.hypot(heel,521-517.6)
o['M4 4.8 보증 하중 N (8.78 mm2 x 310)']=8.78*310; o['강판 탭 벗겨짐 N (물림 3.4, 인장 440 가정, 채움 0.75)']=math.pi*4*3.4*.75*.577*440
lim=min(list(o.values())[-2:]); o['여유 둘']=lim/o['나사 하나 N (550, 둘)']; o['여유 하나']=lim/o['나사 하나만 남았을 때 N (481)']
for k,v in o.items(): print(k,round(v,2))
json.dump(o,open('calc/hook.json','w'),ensure_ascii=False,indent=1)
