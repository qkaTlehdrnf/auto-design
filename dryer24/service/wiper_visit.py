"""서비스 부서) 필터 자동 청소 가지 (도는 망 + 보풀 통) 때문에 더 가는 방문 값. 판매 한 해분. python3 -B wiper_visit.py
비율 (10년 동안 모터·센서·망 걸림·이음으로 한 번 부르는 집 4 %, 나쁨 12 %) 은 가정이고 자료 없음. 도는 부품이 밸브 (1.5 / 6 %) 보다 많아 더 크게 둠. 해마다 고르게, 4 % 폐기.
방문 = 방문비 + 공임 50분 (진단 20, 앞판·앞 틀·묶음 교체와 확인 30; 앞 틀이 나사로 떨어지는 꼴일 때) + 부품 8 $ x 부품 배수. 지금 그림대로면 하우징까지 떼야 해 공임 75분.
손으로 필터를 비우는 수고와 H01 상담이 줄어드는 이득은 0 으로 둠 (시험 전)."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W, recall_leak as L
Q = dict(L.Q); print(Q); B = {k: v[0] for k, v in W.M6.items()}; out = {}
for n, p in (("보통", .04), ("나쁨", .12)):
    for t in (50, 75):
        o = {}
        for k, q in Q.items():
            r = W.R[B[k]]; w = [.1*.96**(i-1) for i in range(1, 11)]; c = r["visit"]+r["lab"]*t+8*r["pk"]; s = sum(w[:r["yrs"]])
            o[k] = dict(한_건=round(c), 보증_안_대당=round(p*s*c, 2), 십년_대당=round(p*sum(w)*c, 2))
        T = sum(Q.values()); o["평균"] = {x: round(sum(o[k][x]*Q[k] for k in Q)/T, 2) for x in ("보증_안_대당", "십년_대당")}
        out[f"{n} {t}분"] = o; print(n, t, o)
json.dump(out, open(os.path.join(W.H, W.O, "wiper_visit.json"), "w"), ensure_ascii=False, indent=1)
