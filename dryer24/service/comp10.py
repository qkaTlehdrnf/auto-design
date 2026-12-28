"""서비스 부서 13) 압축기 10년 보증의 대당 비용, 여섯 시장 (12-27, 벤치마크 뒤). SVC_OUT=out10 python3 -B comp10.py -> out10/comp10.json
근거 있는 입력: 방문비·공임·분해 시간 (warranty.py), 모듈값 module_cost.json. 압축기 고장 자료는 없음 -> 아래는 모두 가정.
- 압축기 고장 = 모듈 고장의 절반, 2년째부터 1년째의 70 % 로 일정. "늙음" 은 6년째부터 해마다 +15 %.
- 냉매 회로가 밀봉이라 압축기만 못 바꾸고 모듈째 줌 (10 kg 모듈값 +10 % 어림).
- 부품만: 고객이 출장·공임을 내므로 청구율 2~5년 60 %, 6~10년 40 %. 공임 포함: 90 %, 80 %. 해마다 4 % 는 버리거나 잃음.
- 할인 없음, 환수·재생 값 0. m = 고장률 배수 (1 시판품 실적, 2 새 제품, 3 나쁜 경우)."""
import json, os, sys
sys.dont_write_bytecode = True
import warranty as W
K = "히트펌프 모듈"; P0 = W.P[K]; W.P[K] = (P0[0], P0[1], P0[2]*1.1, *P0[3:]); W.VAR *= 1.1
B = dict(미국="미국", 캐나다="미국", 한국="한국", 호주="유럽", 유럽="유럽", 영국="유럽")
FULL = dict(미국=1, 캐나다=1, 한국=1, 호주=2, 유럽=2, 영국=2)   # 제품 전체 보증 (서비스·마케팅 목표)
NOW = dict(미국=5, 캐나다=5, 한국=3, 호주=2, 유럽=2, 영국=2)     # 지금 압축기 보증 끝 해. 한국 3년은 분쟁해결기준 (인증 12-27), 공임 포함으로 충당금에 이미 있음
Q = dict(미국=4450, 캐나다=550, 한국=1140, 호주=940, 유럽=330, 영국=1500)  # 3년째 8,900대 (marketing/compete_table.py, 12-27. 옛 13,800~14,800대 계획은 버림)
def cost(mkt, y0, y1, labor, m=1, age=0., claim=None, part=1.):
    r = W.R[B[mkt]]; t = 0
    c = W.call(K, r, 1, 0) if labor else r["pk"]*W.P[K][2]*part
    for y in range(y0+1, y1+1):
        q = W.A["rate1"]*W.P[K][0]*.5*W.A["y2"]*.96**(y-1)*(1+age)**max(0, y-5)*m
        t += q*c*(claim if claim else ((.9 if y <= 5 else .8) if labor else (.6 if y <= 5 else .4)))
    return t
if __name__ == "__main__":
    out = {}
    for k in B:
        f, n = FULL[k], NOW[k]; o = dict(지금끝=n, 한건_부품=round(W.R[B[k]]["pk"]*W.P[K][2]), 한건_공임포함=round(W.call(K, W.R[B[k]], 1, 0)))
        o["지금 (압축기 부품)"] = [round(cost(k, f, n, 0, m), 1) for m in (1, 2, 3)]
        o["10년 부품만 추가"] = [round(cost(k, n, 10, 0, m), 1) for m in (1, 2, 3)]
        o["10년 공임 포함 추가"] = [round(cost(k, f, 10, 1, m)-cost(k, f, n, 0, m), 1) for m in (1, 2, 3)]
        o["나쁨 (3배, 늙음, 모두 청구)"] = [round(cost(k, n, 10, 0, 3, .15, 1.), 1), round(cost(k, f, 10, 1, 3, .15, 1.)-cost(k, f, n, 0, 3), 1)]
        o["연 만$ (2배) 부품만/공임"] = [round(Q[k]*o[x][1]/1e4, 1) for x in ("10년 부품만 추가", "10년 공임 포함 추가")]
        out[k] = o; print(k, json.dumps(o, ensure_ascii=False))
    print("합 연 만$", [round(sum(o["연 만$ (2배) 부품만/공임"][i] for o in out.values()), 1) for i in (0, 1)])
    json.dump(out, open(os.path.join(W.H, W.O, "comp10.json"), "w"), ensure_ascii=False, indent=1)
    # 드럼 모터 10년 부품만 (경쟁품은 "압축기·모터" 를 함께 줌), 제품 전체 보증을 늘릴 때 (경쟁품: 캐나다 Midea 2년, 호주 Hisense 3년, 영국 LG 등록 5년)
    pm = W.P["드럼 모터"]; ex = {}
    for k in B:
        r = W.R[B[k]]; ex[k] = round(sum(2*W.A["rate1"]*pm[0]*W.A["y2"]*.96**(y-1)*(.6 if y <= 5 else .4)*pm[2]*r["pk"] for y in range(FULL[k]+1, 11)), 2)
    print("드럼 모터 10년 부품만 (2배)", ex, "부품값", round(pm[2], 1))
    for k, t in (("캐나다", 2), ("한국", 2), ("호주", 3), ("영국", 5), ("유럽", 3)):
        r = W.R[B[k]]; s = dict(r); v = []
        for y in (FULL[k], t):
            r["yrs"] = y; r["hp_yrs"] = max(y, s["hp_yrs"]); v.append([W.per_unit(B[k], 1, 0, m)[0] for m in (1, 2, 3)])
        r.update(s); ex[f"{k} 전체 {FULL[k]}->{t}년"] = x = [round(b-a, 1) for a, b in zip(*v)]; print(k, FULL[k], t, x)
    out["다른 차이"] = ex; json.dump(out, open(os.path.join(W.H, W.O, "comp10.json"), "w"), ensure_ascii=False, indent=1)
    # 퀘벡 법정 보증 (2026-10-05 뒤 판매, 5년 부품·공임·운송, 법률 12-27): 건조기 전체. 2~5년 청구율 90 %, 잔존 해마다 4 % 감소 (가정). 캐나다 물량 중 퀘벡 22 % (인구 비율로 가정)
    r = W.R["미국"]; s = dict(r); r["yrs"] = r["hp_yrs"] = 1; qc = []
    for m in (1, 2, 3):
        one = W.per_unit("미국", 1, 0, m)[0]; add = one*W.A["y2"]*.9*sum(.96**y for y in range(1, 5)); qc.append((round(one, 1), round(add, 1), round(add-cost("캐나다", 1, 5, 0, m), 1)))
    r.update(s); print("퀘벡 (1년, 2~5년 더함, 압축기 5년 부품 뺀 순증)", qc, "캐나다 평균 +", [round(.22*x[2], 1) for x in qc], "연 만$", round(550*.22*qc[1][2]/1e4, 2))
    allm = {k: round(2*cost(k, NOW[k], 10, 0, 2), 1) for k in B}; print("모듈 전체 10년 부품만 추가 (2배)", allm, "연 만$ 유럽 제외", round(sum(Q[k]*allm[k] for k in B if k != "유럽")/1e4, 2))
    out["퀘벡"] = qc; out["모듈 전체 10년"] = allm; json.dump(out, open(os.path.join(W.H, W.O, "comp10.json"), "w"), ensure_ascii=False, indent=1)
    # 유럽에서 공임까지 청구받는 경우: 압축기 + 드럼 모터 (마케팅 요청 12-27)
    def motor(m, age=0., claim=None):
        c = W.call("드럼 모터", W.R["유럽"], 1, 1); return sum(m*W.A["rate1"]*W.P["드럼 모터"][0]*W.A["y2"]*.96**(y-1)*(1+age)**max(0, y-5)*(claim or (.9 if y <= 5 else .8))*c for y in range(3, 11))
    eu = {m: round(cost("유럽", 2, 10, 1, m)+motor(m), 1) for m in (1, 2, 3)}; eu["나쁨"] = round(cost("유럽", 2, 10, 1, 3, .15, 1.)+motor(3, .15, 1.), 1)
    print("유럽 공임 청구", eu, "연 만$", {k: round(v*Q["유럽"]/1e4, 2) for k, v in eu.items()}); out["유럽 공임 청구"] = eu
    json.dump(out, open(os.path.join(W.H, W.O, "comp10.json"), "w"), ensure_ascii=False, indent=1)
    # 호주 법정 보장으로 나갈 누설 수리비: 모듈 고장의 나머지 절반 (누설·막힘) 을 전부 누설로 봄 (높은 쪽). 3~7년째 청구 50 %, 나쁨 = 3~10년째 모두, 늙음 (가정)
    au = {m: round(cost("호주", 2, 7, 1, m, 0., .5), 1) for m in (1, 2, 3)}; au["나쁨"] = round(cost("호주", 2, 10, 1, 3, .15, 1.), 1)
    print("호주 누설 법정", au, "연 만$", round(au[2]*Q["호주"]/1e4, 2)); out["호주 누설 법정"] = au
    json.dump(out, open(os.path.join(W.H, W.O, "comp10.json"), "w"), ensure_ascii=False, indent=1)
