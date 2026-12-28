"""target_pnl 에 수리망 고정비(서비스 부서 가정 ±50 %)와 Wi-Fi 빼기(-4.3 $, 구매 어림)를 넣은 손익. 실행: python3 -B target_pnl2.py"""
import json, os
import target_pnl as t, price_check as p, distributor as d
NET = dict(US=150e3, CA=30e3, AU=60e3, KR=60e3, EU=80e3, UK=60e3); W = 4.3
def full(var, q, price): return t.pnl(var, q, price)[0] - sum(NET[m] for m in q)
def be(q, price):
    lo, hi = 150, 600
    for _ in range(50):
        x = (lo + hi) / 2; lo, hi = (x, hi) if full(x, q, price) > 0 else (lo, x)
    return round(lo, 1)
now, cut = t.VAR10 - W, t.VAR10 - 36 - W
out = {"변동비": [round(now, 1), round(cut, 1)]}
for us in (1399, 1499):
    pr = dict(t.PRICE, US=us)
    for nm, q in (("전 세계", t.Q["보통"]), ("미국만 7,000", {"US": 7000}), ("미국만 10,000", {"US": 10000}), ("전 세계 낮음", t.Q["낮음"]), ("전 세계 높음", t.Q["높음"])):
        out[f"{us} {nm}"] = dict(지금=round(full(now, q, pr)), 절감뒤=round(full(cut, q, pr)), 손익분기_변동비=be(q, pr))
need = cut + 22
r = {}
for m in ("CA", "AU", "KR", "EU", "UK"):
    lo, hi = 1, 5e6
    for _ in range(80):
        x = (lo + hi) / 2; lo, hi = (x, hi) if d.exw(m, x, .15) < need else (lo, x)
    r[m] = round(lo)
out["유통사 방식에서 절감 뒤 원가를 덮는 소매가"] = r
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "target_pnl2.json"), "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__": print(json.dumps(out, ensure_ascii=False, indent=1))
