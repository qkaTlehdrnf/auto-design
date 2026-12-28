"""서비스 부서 10) 나라별 수리망을 넣은 판매 손익. 구매 모델의 보증(가격의 2~3 %)을 서비스 충당금(고장 3배)으로 바꾸고, 해마다 드는 수리망 고정비를 넣는다.
물량·대당 공헌: purchasing/global_scn.py (탄력성 4, 원가 486.3 / 422, 7 kg 기준). 수리망 고정비 F 는 가정 (견적 아님, ±50 %): 부품 창고, 콜센터, 수리점 계약 관리. python3 markets.py"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../purchasing")); sys.dont_write_bytecode = True
import global_scn as G, sales_model as S
import warranty as W
F = dict(US=150e3, CA=30e3, AU=60e3, KR=60e3, EU=80e3, UK=60e3)          # 유럽은 한 나라만 여는 값
RES = dict(US=31.3, CA=31.3, KR=26.3, EU=39.9, UK=39.9, AU=39.9)          # 충당금 $/대. 캐나다 = 미국, 영국·호주 = 유럽(2년)으로 봄
SUPC = dict(US=5.7, CA=5.7, KR=11.9, EU=8.8, UK=8.8, AU=8.8)              # 모듈 공급사 3년 보증이 확정되면 빠지는 몫
N = dict(US="미국", CA="캐나다", KR="한국", EU="유럽", UK="영국", AU="호주"); out = {}
for full in (486.3, 422.0):
    r = G.run(full, 4); print(f"== 원가 {full}")
    for m, v in r["markets"].items():
        d = S.M[m]; pct = v["price"]*S.FX[d["cur"]]/(1+d["vat"])*d["war"]
        for tag, sup in (("충당금만", 0), ("공급사 보증 있음", SUPC[m])):
            c = v["contrib_unit"] + pct - (max(pct, RES[m]) if m == "US" else RES[m]) + sup      # 미국은 구매가 42 $ 유지
            out[f"{N[m]}|{full:.0f}|{tag}"] = dict(units=v["units"], before=v["contrib_unit"], unit=round(c, 1), net=round(c*v["units"]-F[m]), be_units=round(F[m]/c) if c > 0 else None)
            print(N[m], tag, v["units"], "대, 대당", v["contrib_unit"], "->", round(c, 1), "수리망 뺀 뒤 연", round(c*v["units"]-F[m]), "필요 대수", round(F[m]/c) if c > 0 else "불가")
# 미국 압축기 장기 부품 보증 (밀봉이라 모듈 통째로 줌, 공임은 고객). 압축기 = 모듈 고장의 절반, 청구율 60 % 가정
for yrs in (5, 10):
    q = .028*.24*.5*.7*(yrs-1)*.6*W.HPM*1.5; out[f"압축기 {yrs}년"] = [round(q, 1), round(3*q, 1)]; print("압축기", yrs, "년 부품 보증 대당", round(q, 1), "~", round(3*q, 1))
# 10 kg 감도: 모듈값과 제품 변동비가 10, 20 % 오르면
for k in (1.1, 1.2):
    P0 = W.P["히트펌프 모듈"]; v0 = W.VAR; W.P["히트펌프 모듈"] = (P0[0], P0[1], P0[2]*k, *P0[3:]); W.VAR = v0*k
    x = {r: round(W.per_unit(r, 1, 1, 3)[0], 1) for r in W.R}; out[f"10kg 감도 x{k}"] = x; print("10 kg 감도", k, x); W.P["히트펌프 모듈"] = P0; W.VAR = v0
# 보안 업데이트: 판매 5년 + 마지막 판매 뒤 10년 = 15년, 담당 인력·시험 연 2만~4만 $ (가정)
for n in (14000, 30000):
    x = [round(c*15/(n*5), 1) for c in (20e3, 40e3)]; out[f"보안 업데이트 연 {n}대"] = x; print("보안 업데이트 대당", n, x)
json.dump(out, open(os.path.join(H, "out/markets.json"), "w"), indent=1, ensure_ascii=False)
