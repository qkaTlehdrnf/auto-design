"""마케팅 부서 가격 점검 (2026-12-25): 구매 sales_model 의 시장 조건 + 최신 제조원가. 시판가에서 대당 공헌이익과 손익분기 가격.
실행: python3 price_check.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, "..", "purchasing")
sys.path.insert(0, P); sys.dont_write_bytecode = True
import sales_model as s
mc = json.load(open(os.path.join(P, "out", "module_cost.json")))
FULL = mc["total"]                                   # 한국 제조원가, 연 3만 대
VAR = FULL / 1.12 - mc["tool_total"] / 150000 - 2.7  # 간접 12 %, 금형 상각, 인증 제외
FIX = (FULL - VAR) * 30000
NA_EXTRA = 11.5                                      # 북미 화재 봉쇄 변형
def unit(m, p, duty=None):
    d = s.M[m]; ex = NA_EXTRA if m in ("US", "CA") else 0; pu = p * s.FX[d["cur"]] / (1 + d["vat"])
    t = d["duty"] if duty is None else duty
    return pu * (1 - d["mg"] - d["war"] - d["mkt"]) - d["log"] - (VAR + ex + d["fr"] + t * (FULL + ex) * 1.1)
def breakeven(m, duty=None):
    lo, hi = 1, 5e6
    for _ in range(80):
        x = (lo + hi) / 2; lo, hi = (x, hi) if unit(m, x, duty) < 0 else (lo, x)
    return x
SHELF = dict(US=(1169, 1299, 1399), CA=(780, 853, 1195), KR=(650000, 700000, 760000, 800000, 880000), EU=(320, 349, 374))
if __name__ == "__main__":
    print(f"원가 {FULL:.1f} 변동 {VAR:.1f} 고정비/년 {FIX:,.0f}")
    for m, ps in SHELF.items(): print(m, {p: round(unit(m, p)) for p in ps}, "손익분기", round(breakeven(m)))
    for p in (1299, 1399): print("미국만 팔 때 필요 대수", p, round(FIX / unit("US", p)))
