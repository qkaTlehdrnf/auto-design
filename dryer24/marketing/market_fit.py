"""설계 값을 넣으면 시장별 매력을 판정한다 (마케팅, 2026-12-26).
실행: python3 -B market_fit.py [폭 깊이 높이 kg 드럼L 전압(120/240)]   인자가 없으면 기본 후보 4개.
판정: 1) 자리에 들어가는가 2) 같은 용량 시판품 사이에서 우리 값이 몇 번째인가 3) 중간값에 팔아도 남는 제조원가.
시판가는 market_peers.json (읽은 날짜·출처 포함). 중간값은 표본이 적은 시장에서 흔들리므로 개수를 같이 본다.
한계: 브랜드 차이, 수요량, 새 용량의 원가는 들어 있지 않다. 허용 원가는 대당 손해가 0 인 값이고 고정비를 못 덮는다."""
import json, os, statistics as st, sys
import price_check as p
H = os.path.dirname(os.path.abspath(__file__))
PEERS = json.load(open(os.path.join(H, "market_peers.json")))["peers"]
PRICE = dict(US=1399, CA=1299, AU=1249, KR=949000, EU=779, UK=679)
W_MAX, H_MAX, D_OK, D_MAX = 600, 850, 660, 700     # 시판 10 kg 치수 범위 (폭 595~600, 높이 845~850, 깊이 600~697). 깊이는 문 포함 값으로 넣을 것
FIX_IN_FULL = p.FULL - p.VAR

def fit(w, d, h):
    if w > W_MAX or h > H_MAX: return "탈락: 24인치 자리에 안 들어감"
    if d > D_MAX: return "탈락: 시판 10 kg 보다 깊음"
    return "합격" if d <= D_OK else "주의: 깊은 편"

def allowed_cost(m, price):
    """대당 손해가 0 이 되는 제조원가 (고정비 배분 방식은 지금과 같다고 봄)"""
    v0, f0 = p.VAR, p.FULL
    lo, hi = 0.0, 1500.0
    for _ in range(60):
        x = (lo + hi) / 2; p.FULL, p.VAR = x, x - FIX_IN_FULL
        lo, hi = (x, hi) if p.unit(m, price) > 0 else (lo, x)
    p.VAR, p.FULL = v0, f0
    return lo

def judge(w, d, h, kg, L, volt):
    out = dict(design=dict(w=w, d=d, h=h, kg=kg, L=L, volt=volt), fit=fit(w, d, h), markets={})
    for m, ps in PEERS.items():
        if m in ("US", "CA"): same = [x for x in ps if x["w"] <= 610]
        else: same = [x for x in ps if (x["kg"] == 10 if kg >= 10 else 7 <= x["kg"] <= 9)]
        pr = sorted(x["price"] for x in same); med = st.median(pr)
        r = dict(n=len(pr), low=pr[0], median=med, high=pr[-1], our=PRICE[m], cheaper=sum(x < PRICE[m] for x in pr),
                 allowed_cost_at_median=round(allowed_cost(m, med)))
        if m == "US": r["same_voltage_120"] = [x["price"] for x in same if x.get("volt") == 120]
        out["markets"][m] = r
    return out
if __name__ == "__main__":
    a = sys.argv[1:]
    C = [tuple(float(x) for x in a)] if a else [(600, 640, 850, 7, 105, 120), (600, 660, 850, 10, 118, 120), (650, 640, 850, 10, 125, 120), (686, 780, 990, 20, 220, 240)]
    res = [judge(*c) for c in C]
    if not a: json.dump(res, open(os.path.join(H, "market_fit.json"), "w"), ensure_ascii=False, indent=1)
    for r in res:
        print(r["design"], r["fit"])
        if r["fit"].startswith("탈락"): continue
        for m, x in r["markets"].items(): print("  ", m, x)
