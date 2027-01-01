"""서비스 부서) 리콜이 아닌 보통 고장에서 집 밖에 있게 할 때의 숙박비, 판매 한 해분이 10년 동안 내는 만 $. python3 stay_normal.py. 비율은 모두 가정, 자료 없음.
E31: 10년 누설 비율 (recover.py leak) 의 집 가운데 그날 모듈 교체나 집 밖으로 내기가 안 되는 몫과 기다리는 밤. 나쁨은 막힘과 잘못 뜬 E31 로 건수 2배.
E50: 한 해 0.05 % (나쁨 0.2 %) 의 집에서 뜬다고 봄, 해마다 4 % 폐기. 확인까지 1.5밤 (다음 영업일, 주말 섞임), 나쁨 3밤. 소방관이 그날 확인해 주는 집 30 %, 나쁨 0."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W, recall_leak as L
from recover import leak
a = sum(.96**(y-1) for y in range(1, 11)); out = {}
CASE = {"E31 보통": (leak(10, 2), .2, 2), "E31 나쁨": (leak(10, 3)*2, .5, 5), "E50 보통": (.0005*a, .7, 1.5), "E50 나쁨": (.002*a, 1., 3)}
for n, (q, s, d) in CASE.items():
    m = {k: round(L.Q[k]*q*s*d*L.NI[k]/1e4, 2) for k in L.Q}; T = L.T
    out[n] = dict(번호_뜬_집=round(T*q), 숙박_집=round(T*q*s), 밤=d, 한_건=round(sum(L.Q[k]*L.NI[k] for k in L.Q)/T*d), 회사가_냄=round(sum(m.values()), 1), 대당=round(sum(m.values())*1e4/T, 2), 시장=m)
    print(n, out[n])
json.dump(out, open(os.path.join(W.H, W.O, "stay_normal.json"), "w"), ensure_ascii=False, indent=1)
