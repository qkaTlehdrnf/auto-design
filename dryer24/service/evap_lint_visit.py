"""서비스 부서) 자동 세척이 없는 시장 (미국·캐나다·한국) 에서 증발기 앞면 보풀 때문에 기사가 가는 값. 판매 한 해분, 10년. python3 -B evap_lint_visit.py
비율 (10년 동안 한 번 부르는 집 5 %, 나쁨 20 %) 은 가정이고 자료 없음. 뒤로 갈수록 늘게 (나이에 비례) 나눔. 해마다 4 % 폐기. 방문 = 방문비 + 공임 45분 (진단 20, 필터 2 와 막이 나사 넷을 빼고 솔질, 기준 회전수 다시 재기 25; 어림)."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W, recall_leak as L
B = {k: v[0] for k, v in W.M6.items()}; out = {}
for n, p in (("보통", .05), ("나쁨", .20)):
    o = {}
    for k in ("미국", "캐나다", "한국"):
        r = W.R[B[k]]; w = [i/55*.96**(i-1) for i in range(1, 11)]; c = r["visit"]+r["lab"]*45
        inw = sum(w[:r["yrs"]]); o[k] = dict(집=round(L.Q[k]*p*sum(w)), 한_건=round(c), 보증_안_만달러=round(L.Q[k]*p*inw*c/1e4, 2), 보증_뒤_만달러=round(L.Q[k]*p*(sum(w)-inw)*c/1e4, 2))
    o["합"] = {q: round(sum(o[k][q] for k in ("미국", "캐나다", "한국")), 2) for q in ("집", "보증_안_만달러", "보증_뒤_만달러")}; out[n] = o; print(n, o)
json.dump(out, open(os.path.join(W.H, W.O, "evap_lint_visit.json"), "w"), ensure_ascii=False, indent=1)
