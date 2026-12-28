"""서비스 부서 11) 10 kg 목표 제품의 나라별 수리망 손익. 물량·값: marketing/target_pnl.py (3년째 가정, 수요 조사 아님), 변동 원가 433.4 $ (구매 어림)와 -36 $.
변동 원가에는 조립 인건비가 없어 대당 22 $ (생산기술 셀, 1.5만 대)를 따로 뺀다. 충당금은 모듈·제품값 +10 % 감도 값. 금형·인증·간접비는 빼지 않음. python3 -B markets10.py"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
for d in ("../purchasing", "../marketing"): sys.path.insert(0, os.path.join(H, d))
import target_pnl as T, sales_model as S
F = dict(US=150e3, CA=30e3, AU=60e3, KR=60e3, EU=80e3, UK=60e3); LAB = 22.0     # F 는 가정 ±50 %
RES = dict(US=32.8, CA=32.8, KR=29.5, EU=42.2, UK=42.2, AU=42.2)
N = dict(US="미국", CA="캐나다", KR="한국", EU="유럽", UK="영국", AU="호주"); out = {}
for var in (433.4, 397.4):
    T.p.VAR, T.p.FULL = var, var + 70
    for m, P in T.PRICE.items():
        d = S.M[m]; pct = P*S.FX[d["cur"]]/(1+d["vat"])*d["war"]
        c = T.p.unit(m, P) + pct - (max(pct, RES[m]) if m == "US" else RES[m]) - LAB
        r = dict(unit=round(c, 1), need=round(F[m]/c) if c > 0 else None, **{k: round((c*q[m]-F[m])/1e4, 1) for k, q in T.Q.items()})
        out[f"{N[m]}|{var}"] = r; print(var, N[m], r)
    print(var, "미국 뺀 합", {k: round(sum(out[f"{N[m]}|{var}"][k] for m in N if m != "US"), 1) for k in T.Q})
json.dump(out, open(os.path.join(H, "out/markets10.json"), "w"), ensure_ascii=False, indent=1)
# 유통사가 수리·보증을 모두 맡을 때 우리가 더 줄 수 있는 마진의 한도 (%p, 소매가 세전 기준) = (충당금 + F/물량) / 세전 소매가. 유통사가 보증을 안 맡으면 F 몫만.
lim = {}
for m, P in T.PRICE.items():
    d = S.M[m]; net = P*S.FX[d["cur"]]/(1+d["vat"])
    lim[N[m]] = {k: [round(100*(RES[m]+F[m]/q[m])/net, 1), round(100*F[m]/q[m]/net, 1)] for k, q in T.Q.items()}
    print(N[m], round(net), lim[N[m]])
    if m != "US": print("   보통 물량 연 차이 (유통사 +10 %p, 보증 포함) 만 $:", round((RES[m]*T.Q["보통"][m]+F[m]-.1*net*T.Q["보통"][m])/1e4, 1))
out["유통사 마진 한도 %p [보증 포함, 수리망만]"] = lim
json.dump(out, open(os.path.join(H, "out/markets10.json"), "w"), ensure_ascii=False, indent=1)
