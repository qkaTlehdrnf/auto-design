"""서비스 부서) 증발기 자동 세척 (호주·유럽·영국) 때문에 더 가는 방문 값. 판매 한 해분, 10년. python3 -B wash_visit.py
비율 (10년 동안 밸브·호스·막대·E80 로 한 번 부르는 집 1.5 %, 나쁨 6 %) 은 가정이고 자료 없음. 해마다 고르게, 4 % 폐기. 방문 = 방문비 + 공임 65분 (진단 20 + 교체와 세척 확인 45) + 부품 3 $ x 부품 배수.
줄어드는 보풀 방문은 시험 전이라 0 으로 둠. 대수는 구매 round2.md 의 세 시장 값 (약 2,490대)."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W
Q = dict(호주=788, 유럽=342, 영국=1356); out = {}
for n, p in (("보통", .015), ("나쁨", .06)):
    o = {}
    for k, q in Q.items():
        r = W.R[W.M6[k][0]]; w = [.1*.96**(i-1) for i in range(1, 11)]; c = r["visit"]+r["lab"]*65+3*r["pk"]
        inw = sum(w[:r["yrs"]]); o[k] = dict(집=round(q*p*sum(w), 1), 한_건=round(c), 보증_안_만달러=round(q*p*inw*c/1e4, 3), 십년_모두_만달러=round(q*p*sum(w)*c/1e4, 3))
    o["합"] = {x: round(sum(o[k][x] for k in Q), 2) for x in ("집", "보증_안_만달러", "십년_모두_만달러")}
    o["보증_안_대당_달러"] = round(o["합"]["보증_안_만달러"]*1e4/sum(Q.values()), 2); o["십년_모두_대당_달러"] = round(o["합"]["십년_모두_만달러"]*1e4/sum(Q.values()), 2)
    out[n] = o; print(n, o)
json.dump(out, open(os.path.join(W.H, W.O, "wash_visit.json"), "w"), ensure_ascii=False, indent=1)
