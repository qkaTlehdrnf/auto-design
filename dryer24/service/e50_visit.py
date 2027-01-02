"""서비스 부서) E50 첫 방문을 회사가 낼 때 (잠정, 2027-01-01) 판매 한 해분이 10년 동안 내는 값. python3 -B e50_visit.py
비율은 stay_normal.py 와 같은 가정 (한 해 0.05 %, 나쁨 0.2 %, 해마다 4 % 폐기), 자료 없음. 보증 안 방문은 충당금에 있으므로 보증 뒤만 새로 더함. 방문 = 방문비 + 진단 45분, 밤·주말 웃돈은 방문비의 절반을 집의 30 % (나쁨 60 %) 에 (가정)."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W, recall_leak as L
B = {k: v[0] for k, v in W.M6.items()}; out = {}
for n, rate, off in (("보통", .0005, .3), ("나쁨", .002, .6)):
    num = tot = late = 0; m = {}
    for k in L.Q:
        r = W.R[B[k]]; y = sum(.96**(i-1) for i in range(1, 11)); y2 = sum(.96**(i-1) for i in range(r["yrs"]+1, 11))
        c = r["visit"]*(1+.5*off)+r["lab"]*45; num += L.Q[k]*rate*y; late += L.Q[k]*rate*y2; m[k] = round(L.Q[k]*rate*y2*c/1e4, 2); tot += L.Q[k]*rate*y2*c
    out[n] = dict(E50_집=round(num), 보증_뒤_집=round(late), 만달러=round(tot/1e4, 2), 한_건=round(tot/late), 대당=round(tot/L.T, 2), 시장=m); print(n, L.T, out[n])
json.dump(out, open(os.path.join(W.H, W.O, "e50_visit.json"), "w"), ensure_ascii=False, indent=1)
