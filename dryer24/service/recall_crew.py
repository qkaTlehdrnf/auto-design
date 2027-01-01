"""서비스 부서) 큰 누설 리콜에서 회수만 하는 두 사람 조를 따로 꾸릴 때 밤 수와 합. python3 recall_crew.py. 모두 가정, 자료 없음.
전화: 첫날 30 %, 나머지는 13일에 고르게. 먼저 온 집부터. 기사 방문 수는 recall_leak.py 의 평균 밤 수 (5,000대 7밤, 3.35만 대 14밤) 가 나오게 거꾸로 맞춤.
기사는 하루 6집, 회수 조는 하루 4집 (인증 137절). 가스가 나온 집은 회수 업체 몫. 조는 대수에 비례해 나라에 나눔. 나라 안의 거리는 무시하므로 낮은 쪽."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W, recall_leak as L
NI = L.NI; CALL = {5000: (7.6, 42), 33500: (40, 213)}
PICK = dict(미국=170, 캐나다=155, 한국=45, 호주=130, 유럽=120, 영국=120)      # 두 사람 회수 한 집 + 검지기 (어림)
DISP = dict(미국=165, 캐나다=120, 한국=39, 호주=110, 유럽=115, 영국=127)       # 냉매 회수 (구매 값의 낮은 쪽), 한 대
START = 650*2 + 2500                                                        # 조 하나 처음 꾸리기: 교육 두 사람, 검지기와 장비 $
def nights(n, cap):
    q = 0.; tot = 0.; d = 0
    while d < 14 or q > .5:
        q += n*.3 if d == 0 else (n*.7/13 if d < 14 else 0); q -= min(q, cap); tot += q; d += 1     # 그날 못 간 집마다 하룻밤
        if d > 2000: break
    return tot/n, d
def fit(n, t):
    a, b = 1., n
    for _ in range(60):
        m = (a+b)/2; a, b = (m, b) if nights(n, m)[0] > t else (a, m)
    return b
def one(k, collect):
    """collect=0: 기사가 먼저 가고 그 자리에서 고침 (recall_leak 과 같음). 1: 회수 먼저 (법률 37절), 그다음 수리 40 %, 교환 30, 환급 30. 수리품은 창고에서 고쳐 다시 배송."""
    b, d = W.M6[k]; r = W.R[b]; old = dict(r); r.update(d); K = "히트펌프 모듈"; part = W.P[K][2]
    if collect: v = PICK[k] + .6*DISP[k] + .4*(part*r["pk"] + r["lab"]*W.T0["밀봉 히트펌프 모듈"]["minutes"] + r["swap"]) + .3*W.call(K, r, 1, 1) + .3*r["price"]
    else: v = r["visit"]*1.5 + r["lab"]*40 + .4*W.call(K, r, 1, 0) + .3*W.call(K, r, 1, 1) + .3*(r["price"]+r["swap"])
    r.clear(); r.update(old); return v
GAS = .05                                       # 한 번이라도 가스가 나온 집 (가정). 회수 업체가 옴: 2밤 더, FEE 의 높은 쪽 두 배
VEND = ("캐나다", "한국", "호주", "유럽", "영국")   # 까닭이 냉매 관이면 0 인 제품도 회수 업체 차로만 (법률 40·41절). 미국만 우리 차. 집 밖까지는 회수 조가 내가므로 숙박은 그때 끝남
TRUCK = {k: (45 if k == "한국" else 90)*1.35 for k in VEND}   # 업체 차 한 집 $: 구매 12-31, 차 하루 300~600 (한국 150~300) 의 가운데, 하루 5집, 급히 부르는 웃돈 35 %. 구매 12-31 23:23: 24시간 안 회수의 주말·휴일 웃돈으로 차 값 +7~14 % → 5,000대 30조 +0.4만~0.9만, 3.35만 대 200조 +3.6만~7.3만 $, 합의 0.3 % 라 넣지 않음. 기본 계약 연 1.25만~4.5만 $ 는 고정비로 따로
NOUT = dict(미국=.25, 캐나다=.25, 한국=.8, 호주=.15, 유럽=.5, 영국=.3)   # 바깥에 둘 자리가 없는 집 (가정). 업체와 시각을 맞춰야 해서 조가 하루에 가는 집이 절반. 미국은 우리 차라 해당 없음
if os.environ.get("NIGHT") == "0": NOUT = {k: 1. for k in L.Q}   # QA 가 문 떼기를 합격시키기 전 (인증 148절): 밤새 두지 않으므로 미국 밖 모든 집이 업체와 시각을 맞춤
FEEH = dict(미국=350, 캐나다=255, 한국=88, 호주=235, 유럽=250, 영국=270)
PER = 4                                         # 두 사람 조 하루 (한 집 60~90분 + 이동)
out = {}
for N, t0 in ((500, 2), (5000, 7), (33500, 14)):
    H = {k: N*L.Q[k]/L.T*L.RESP for k in L.Q}; n = sum(H.values()); cap = fit(n, t0); rows = []; C = {500: (2.6, 15), **CALL}[N]
    for P in (0, 2, 5, 10, 30, 60, 100, 200):
        rec = lod = 0.; ni = {}
        for k in H:
            pr = P*H[k]/n*(1/(1+NOUT[k]) if k in VEND else 1); c1 = cap*H[k]/n; c2 = pr*PER; w, _ = nights(H[k], c1+c2); s = c2/(c1+c2)
            g = GAS*2 if P else 0; ni[k] = round(w+g, 1); lod += H[k]*(w+g)*NI[k]/1e4
            rec += H[k]*((1-s)*one(k, 0) + s*(one(k, 1) + (TRUCK[k] if k in VEND else 0)) + (GAS*FEEH[k]*2 if P else 0))/1e4
        st = P*START/1e4; x = [rec+st+c for c in C]
        rows.append(dict(조=P, 업체_차_하루=round(sum(P*H[k]/n*PER/(1+NOUT[k]) for k in VEND)/10, 1), 밤=ni, 리콜=round(rec), 꾸리기=round(st, 1), 숙박=[round(lod*a, 1) for a in (1, .6, .3)], 합_모두=[round(lod+y) for y in x], 합_60=[round(.6*lod+y) for y in x], 합_30=[round(.3*lod+y) for y in x]))
    out[str(N)] = rows; print(N, "응한 집", round(n)); [print("  ", r) for r in rows]
json.dump(out, open(os.path.join(W.H, W.O, "recall_crew_qa_before.json" if os.environ.get("NIGHT") == "0" else "recall_crew.json"), "w"), ensure_ascii=False, indent=1)
