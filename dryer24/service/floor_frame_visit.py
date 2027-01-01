"""서비스 부서) 바닥에 서는 틀에 얹은 집에서 보증 방문 한 번에 더 드는 둘째 사람과 승강 장비 값. python3 floor_frame_visit.py. 비율과 장비 값은 가정, 견적 없음.
더 드는 값 = 출장비 0.5배 + 내리고 다시 올리는 작업 (두 사람 x 70분) + 승강 장비 (stacked.py 와 같음: 임대 70 %, 업체 30 %). 내려야 하는 고장은 terms.py 의 56 % (모듈 24 % 포함). 모듈 고장은 제품 교환이라 배송 두 사람이 이미 보증비 (swap) 에 있어 승강 장비 값만 더함.
고장 아닌 방문은 내리지 않음."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W
EQ = {"미국": (50, 300), "한국": (35, 120), "유럽": (50, 250)}; A = W.A; out = {}
for k, (b, d) in W.M6.items():
    r = dict(W.R[b]); r.update(d); one = .5*r["visit"] + r["lab"]*140 + .7*EQ[b][0] + .3*EQ[b][1]
    f = lambda yrs: A["rate1"]*(1+A["y2"]*(yrs-1)); eq = .7*EQ[b][0] + .3*EQ[b][1]; hp = W.P["히트펌프 모듈"][0]
    q1, q2 = hp*f(r["hp_yrs"]), (.56-hp)*f(r["yrs"]); q = q1+q2; tot = q1*eq + q2*one
    out[k] = dict(한_번_더=round(one), 보증_안_방문_한대=[round(q*m, 3) for m in (2, 3)], 대당=[round(tot*m, 1) for m in (2, 3)]); print(k, out[k])
json.dump(out, open(os.path.join(W.H, W.O, "floor_frame_visit.json"), "w"), ensure_ascii=False, indent=1)
