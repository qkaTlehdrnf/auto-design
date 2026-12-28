"""10 kg 목표 제품 연 손익 (마케팅 12-26 22:30 KST, target_pnl2 를 대신함). 실행: python3 -B target_pnl3.py
변동비 = 구매 volume_scn.VAR + 10 kg 증분 10 $ (7 cc) - Wi-Fi 2.2 $ (모듈 1.7 + 인증 0.5; 보안 비용은 고정비에 원래 안 넣음).
판매 방식 = 구매·서비스 기본안: 미국·캐나다·한국은 직접 수리망, 유럽·영국·호주는 보증까지 맡는 유통사 (마진 +10~12.8 %p).
절감 36 = 처음 목표, 절감 55 = 구매 후보 전부 (12-26 13:23, 판정이 남은 조건부 포함). 물량은 가정, 수리망 비용은 ±50 % 가정."""
import copy, json, os
import price_check as p
BASE = copy.deepcopy(p.s.M)               # volume_scn 이 s.M 의 보증·마진을 바꾸기 전 값
import target_pnl as t, distributor as d
v, s = t.v, p.s
NET = dict(US=150e3, CA=30e3, KR=60e3)
VAR = v.VAR + 10 - 2.2
def full(var, q, price):
    p.VAR, p.FULL = var, var + 70
    n = sum(q.values()); lab = v.LAB[min(v.LAB, key=lambda k: abs(k - n))]
    fix = lab * n + (v.JIG_V(n) + v.TOOL_PARTS + 50000 + v.CERT) / 5 + v.OH_FIX_YR
    return sum(p.unit(m, price[m]) * q[m] for m in q) - fix - sum(NET.get(m, 0) for m in q)
def be(q, price):
    lo, hi = 50, 700
    for _ in range(50):
        x = (lo + hi) / 2; lo, hi = (x, hi) if full(x, q, price) > 0 else (lo, x)
    return round(lo, 1)
out = {"변동비": dict(지금=round(VAR, 1), 절감36=round(VAR - 36, 1), 절감55=round(VAR - 55, 1))}
for us in (1399, 1499):
    pr = dict(t.PRICE, US=us)
    for nm, q in (("전 세계", t.Q["보통"]), ("미국만 7,000", {"US": 7000}), ("미국만 10,000", {"US": 10000}), ("미국만 2,800", {"US": 2800}), ("전 세계 낮음", t.Q["낮음"]), ("전 세계 높음", t.Q["높음"])):
        out[f"{us} {nm}"] = [round(full(VAR - c, q, pr) / 1e4) for c in (0, 36, 55)] + [be(q, pr)]
out["대당_절감36 (인건비·고정비 전)"] = {}
p.VAR, p.FULL = VAR - 36, VAR + 34
for m, x in dict(t.PRICE, US=1499).items(): out["대당_절감36 (인건비·고정비 전)"][m] = round(p.unit(m, x))
cur = copy.deepcopy(s.M); s.M.clear(); s.M.update(BASE); r = {}
for c in (36, 55):
    r[c] = {}
    for m in ("CA", "AU", "KR", "EU", "UK"):
        lo, hi = 1, 5e6
        for _ in range(80):
            x = (lo + hi) / 2; lo, hi = (x, hi) if d.exw(m, x, .15) < VAR - c + 25 else (lo, x)
        r[c][m] = round(lo)
s.M.clear(); s.M.update(cur)
out["유통사 15 % 에서 원가를 덮는 소매가"] = r
if __name__ == "__main__":
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "target_pnl3.json"), "w"), ensure_ascii=False, indent=1)
    for k, x in out.items(): print(k, x)
