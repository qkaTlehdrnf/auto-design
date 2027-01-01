"""서비스 부서 14) 새는 모듈을 냉매 회수 업체가 가져가는 비용 (어림, 12-31). SVC_OUT=out10 python3 -B recover.py -> out10/recover.json
출동비 = 구매 어림 (공개 자료에서 미룬 값, 시장별 가격표 아님). 모듈 고장의 절반을 누설로 봄 (comp10.py 와 같은 높은 쪽 가정).
방문 때도 아직 새는 몫 S: 자료 없음, 30 % 가정, 높은 쪽 100 %. 충당금 표에는 더하지 않은 따로 줄: 나라에 따라 업체가 필요 없으면 0 이 됨 (인증 답 대기. 미국은 업체 회수, 법률 첫 확인)."""
import json, os, sys
sys.dont_write_bytecode = True
import warranty as W
from comp10 import B, FULL, K, Q
FEE = dict(미국=(165, 350), 캐나다=(120, 255), 한국=(39, 88), 호주=(110, 235), 유럽=(115, 250), 영국=(127, 270)); S = (.3, 1.)   # 구매 12-31 고침: 가연성 냉매 교육 업체 (미국·유럽 값, 나머지는 같은 비율)
HP = {k: max(v, 3) if k == "한국" else v for k, v in FULL.items()}   # 모듈까지 무상인 해
def leak(yrs, m): return sum(m*W.A["rate1"]*.24*.5*(1 if y == 1 else W.A["y2"])*.96**(y-1) for y in range(1, yrs+1))
if __name__ == "__main__":
    out = {"10년 누설 % (고장률 1, 2, 3배)": [round(100*leak(10, m), 2) for m in (1, 2, 3)], "그중 방문 때도 새는 % (2배, 몫 30/100)": [round(100*leak(10, 2)*s, 2) for s in S]}
    for k, (a, b) in FEE.items():
        f = lambda y: dict(보통=round(leak(y, 2)*S[0]*(a+b)/2, 2), 높음=round(leak(y, 3)*S[1]*b, 2))
        out[k] = dict(무상해=HP[k], 보증안=f(HP[k]), 십년_모두_우리부담=f(10))
    for n in ("보증안", "십년_모두_우리부담"): out["연 만$ "+n] = {t: round(sum(Q[k]*out[k][n][t] for k in FEE)/1e4, 2) for t in ("보통", "높음")}
    # 안: 산 날부터 10년, 누설이 확인되면 회사가 냄 (확인 방문, 환기, 떼기, 회수, 운반. 수리비 제외). 사용자 결정 전, 법률·마케팅 의견 12-31
    # 가정: 확인·환기 90분 (기사 1), 아직 새는 몫 S 만 둘째 방문 (2명, 떼기·지키기 120분씩) + 회수 업체 (운반 포함). 다 샌 제품은 첫 방문으로 끝
    # 보증 안의 첫 방문은 이미 충당금에 있어 뺌. 헛출동 한 번 = 방문 + 진단 20분. 호주·영국의 법정 보장 몫과 겹칠 수 있음 (빼지 않음)
    def plan(k, m, s, fee, false, mode=2):   # mode: 2 우리 기사 2명 + 업체, 1 우리 기사 1명 + 업체 1명, 0 업체만 2명 (떼기 120분, 시간값 우리 공임의 1.5배 가정)
        r = W.R[B[k]]; one = r["visit"]+r["lab"]*90; two = fee+(mode*(r["visit"]+r["lab"]*120) if mode else 2*1.5*r["lab"]*120); idle = r["visit"]+r["lab"]*W.A["diag"]
        n, t = leak(HP[k], m), leak(10, m); return n*s*two, (t-n)*(one+s*two+false*idle), one, two
    # 가 = 확인된 때만 무료 (헛출동 0). 나 = 전화로 가린 뒤 의심되면 첫 방문은 결과와 상관없이 무료: 누설 한 건마다 헛출동 보통 1번, 나쁨 3번 (자료 없음, 가정)
    # 가+ = 쉭 소리·충격·냉매 번호가 있으면 결과와 상관없이 무료: 누설 한 건마다 헛출동 보통 0.6번, 나쁨 2번 (뚜렷한 근거 0.3/1 + 모르거나 걱정해서 누설로 접수 0.3/1. 자료 없음, 가정). 누설로 접수한 방문은 모두 무료 (법률 12-31). 전화 안내 값은 넣지 않음
    # H07 두 번 안내 (12-31): 이 글로 온 방문도 누설 방문으로 접수하면 누설 한 건마다 헛출동이 보통 +1.0, 나쁨 +2.5 (가정) -> 가+ (1.6, 4.5), 나 (2, 5.5): W 길 만$ 가+ 21.7/61.1, 나 23.2/66.6. 아래 표는 이 몫을 넣기 전
    # 다 = 전화 가리기가 듣지 않아 보증 뒤 모든 고장의 첫 방문이 무료가 되는 끝 값 (누설 = 고장의 12 % -> 누설 한 건마다 7.3번)
    PL = {"가 확인된 때만 무료": (0, 0), "가+ 뚜렷한 근거가 있으면 첫 방문 무료": (.6, 2), "나 첫 방문 무료": (1, 3), "다 가리기 실패": (.88/.12, .88/.12)}
    for n, (f1, f2) in PL.items():
        t = [0, 0]
        for k, (a, b) in FEE.items():
            x, y = plan(k, 2, S[0], (a+b)/2, f1), plan(k, 3, S[1], b, f2); v = [round(x[0]+x[1], 1), round(y[0]+y[1], 1)]
            out[k][n+" 대당 [보통, 나쁨]"] = v; out[k]["건당 [첫 방문, 새는 모듈 둘째 방문+회수]"] = [round(x[2]), round(x[3])]; t = [t[0]+Q[k]*v[0]/1e4, t[1]+Q[k]*v[1]/1e4]
        out[n+", 판매 한 해분 만$ [보통, 나쁨]"] = [round(v, 1) for v in t]
    md = {}
    for lab, mode in (("기사 2명 + 업체 (지금 값)", 2), ("기사 1명 + 업체 1명", 1), ("업체만 2명", 0)):
        d = {"미국 둘째 방문 한 건": round(plan("미국", 2, .3, 225, 0, mode)[3]), "한국": round(plan("한국", 2, .3, 55, 0, mode)[3])}
        for n in list(PL)[:3]:
            d[n] = [round(sum(Q[k]*sum(plan(k, m, s, sum(FEE[k])/2 if m == 2 else FEE[k][1], PL[n][i], mode)[:2]) for k in FEE)/1e4, 1) for i, (m, s) in enumerate(((2, S[0]), (3, S[1])))]
            d[n+" 미국 대당"] = [round(sum(plan("미국", m, s, f, PL[n][i], mode)[:2]), 1) for i, (m, s, f) in enumerate(((2, S[0], 225), (3, S[1], 300)))]
        md[lab] = d
    out["둘째 방문 인원별 만$ [보통, 나쁨]"] = md
    # 마지막 셈 (인증 89, 90절): 둘째 방문은 기사 1명 + 업체 1명, 새 모듈을 같은 날 닮. 다 샌 모듈도 비운 뒤에만 운반하므로 그 값을 더함 (위 표에는 빠져 있었음)
    # 보증 안: 모듈 교체 방문이 이미 충당금에 있으니 회수비만 더함. 보증 뒤: 새 모듈값과 다는 공임은 고객, 떼기·회수는 회사. 보증 뒤 고치는 집 30 % (가정)
    # 다 샌 모듈: V 업체 (방문 + 떼기 60분 + 회수비), T 자격 있는 기사가 첫 방문에 (떼기 60 + 압력 확인 45분, 회수기·교육 값 빠짐), W = V 인데 안 고치는 집은 떼지 않고 제품째 폐가전 (인증 92절 수용: 표 붙이기·업체 알림 20분 + 끌어가기 HAUL, 값은 구매 12-31 범위의 가운데)
    HAUL = dict(미국=125, 캐나다=105, 한국=0, 호주=60, 유럽=25, 영국=30); FIX = .3; last = {}
    for n in list(PL)[:3]:
        last[n] = {}
        for way in "VTW":
            v = []; us = []
            for i, (m, sh) in enumerate(((2, S[0]), (3, S[1]))):
                tot = 0
                for k in FEE:
                    r = W.R[B[k]]; fee = sum(FEE[k])/2 if i == 0 else FEE[k][1]; a, b = leak(HP[k], m), leak(10, m)-leak(HP[k], m)
                    one = r["visit"]+r["lab"]*90; idle = r["visit"]+r["lab"]*20; two = r["visit"]+r["lab"]*120+fee
                    e_in = r["lab"]*45 if way == "T" else fee; e_out = {"V": r["visit"]+r["lab"]*60+fee, "T": r["lab"]*105, "W": FIX*(r["visit"]+r["lab"]*60+fee)+(1-FIX)*(r["lab"]*20+HAUL[k])}[way]
                    c = a*(sh*fee+(1-sh)*e_in)+b*(one+PL[n][i]*idle+sh*two+(1-sh)*e_out); tot += Q[k]*c
                    if k == "미국": us.append(round(c, 1))
                v.append(round(tot/1e4, 1))
            last[n][way] = dict(만달러=v, 미국대당=us)
    out["마지막 셈 [보통, 나쁨]"] = last
    # H 거점 기사: (출시 뒤 3년, 다 찬 뒤) 사람 수와 맡는 몫 (가정). 한 사람 연 값 = 장비 460~960 + 교육 중간값/4년 (구매 어림)
    HUB = dict(미국=(4, 8, .5), 캐나다=(0, 0, 0.), 한국=(0, 0, 0.), 호주=(1, 2, .5), 유럽=(0, 0, 0.), 영국=(2, 2, .8)); EDU = dict(미국=650, 캐나다=650, 한국=260, 호주=820, 유럽=930, 영국=800)
    hub = {}; tot = {n: [0, 0] for n in list(PL)[:3]}; us = {}
    for k in FEE:
        r = W.R[B[k]]; n0, n3, cov = HUB[k]; hc = [n3*(x+EDU[k]/4) for x in (710, 960)]; fee = sum(FEE[k])/2
        cases = Q[k]*leak(10, 2)*(1-S[0]); y3 = Q[k]*leak(3, 2)*(1-S[0]); save = r["visit"]+r["lab"]*60+fee-r["lab"]*105
        hub[k] = {"거점 기사 [3년째, 다 찬 뒤]": [n0, n3], "맡는 몫": cov, "누설 건 [3년째 해, 다 찬 해]": [round(y3/(1-S[0]), 1), round(cases/(1-S[0]), 1)], "그중 다 샌 건": [round(y3, 1), round(cases, 1)], "한 건 절감 $ (보증 뒤)": round(save), "한 사람 본전 건수/년": round(hc[0]/n3/save, 1) if n3 else round((710+EDU[k]/4)/save, 1)}
        for n in tot:
            for i, (m, sh) in enumerate(((2, S[0]), (3, S[1]))):
                f = fee if i == 0 else FEE[k][1]; a, b = leak(HP[k], m), leak(10, m)-leak(HP[k], m)
                one = r["visit"]+r["lab"]*90; idle = r["visit"]+r["lab"]*20; two = r["visit"]+r["lab"]*120+f
                ein = cov*r["lab"]*45+(1-cov)*f; eo = cov*r["lab"]*105+(1-cov)*(r["visit"]+r["lab"]*60+f)
                c = a*(sh*f+(1-sh)*ein)+b*(one+PL[n][i]*idle+sh*two+(1-sh)*eo)+hc[i]/Q[k]; tot[n][i] += Q[k]*c
                if k == "미국": us.setdefault(n, []).append(round(c, 1))
    # 압력 0 을 확인하지 못한 제품 (거점 기사가 없으면 모두) 은 폐가전 업체가 받겠다고 할 때만 (인증 93절). 거절 몫 x 는 업체 회수로 돌아감 (방문 60분 + 회수비, 끌어가기는 그대로)
    ref = {}
    for x in (0, .5, 1.):
        ref[f"거절 {x:.0%}"] = [round(sum(Q[k]*(leak(10, m)-leak(HP[k], m))*(1-S[0])*(1-FIX)*(W.R[B[k]]["lab"]*20+HAUL[k]+x*(W.R[B[k]]["visit"]+W.R[B[k]]["lab"]*60+sum(FEE[k])/2)) for k in FEE)/1e4, 1) for m in (2,)][0]
    out["안 고치는 다 샌 제품 몫 만$ (가+ 18.0 에 0 % 로 들어 있음)"] = ref; out["그 건수 (10년)"] = round(sum(Q[k]*(leak(10, 2)-leak(HP[k], 2))*(1-S[0])*(1-FIX) for k in FEE))
    out["거점 기사를 폐가전 길과 함께 둘 때 한 사람의 연 건수 (다 찬 뒤)"] = {k: round(Q[k]*leak(10, 2)*(1-S[0])*HUB[k][2]*((leak(HP[k], 2)+FIX*(leak(10, 2)-leak(HP[k], 2)))/leak(10, 2))/HUB[k][1], 1) for k in FEE if HUB[k][1]}
    # 보수 모듈 재고: 항공 금지 (인증 92절). 한 해 필요 = 무상 기간 고장 전부 + 그 뒤 30 %, 고장률 2배. 배로 다시 채우는 주수 (구매 확인 12-31: 8~10주). 재고 = 그동안 수요의 95 % 를 덮는 푸아송 수
    import math
    def q95(l):
        c = p = math.exp(-l); n = 0
        while c < .95: n += 1; p *= l/n; c += p
        return n
    LT = dict(미국=9, 캐나다=10, 한국=2, 호주=8, 유럽=10, 영국=10); st = {}
    for k in FEE:
        v = [2*Q[k]*(leak(min(HP[k], y), 2)+.3*max(0, leak(y, 2)-leak(HP[k], 2))) for y in (3, 10)]; st[k] = {"한 해 필요 [3년째, 다 찬 뒤]": [round(x) for x in v], "채우는 주": LT[k], "나라 안 재고 [3년째, 다 찬 뒤]": [q95(x*LT[k]/52) for x in v], "재고 돈 $ (모듈값만)": [round(q95(x*LT[k]/52)*W.P[K][2]) for x in v]}
    out["보수 모듈 재고"] = st
    # 재주문 점 = 채우는 동안 수요의 95 % 를 덮는 수 (위 재고). 가진 것 + 오는 것이 이 수 아래면 다음 배에 바로, 한 번에 4주치 (최소 2)
    # 재고가 떨어진 때의 교환: 떨어질 몫 = 그 푸아송에서 모자라는 기대 개수 / 수요. 교환과 모듈 수리의 한 건 차이. 충당금 (terms.py, per_unit(…, 1, 1, 3)) 은 이미 모듈 고장을 모두 제품 교환으로 셈
    rp = {}
    for k in FEE:
        y = st[k]["한 해 필요 [3년째, 다 찬 뒤]"][0]; l = y*LT[k]/52; n = q95(l); p = math.exp(-l); short = 0
        for i in range(1, 200): p *= l/i; short += max(0, i-n)*p
        r = W.R[B[k]]; sw, rep = W.call(K, r, 1, 1), W.call(K, r, 1, 0); inw = Q[k]*2*leak(HP[k], 2)
        rp[k] = {"재주문 점": n, "한 번에": max(2, math.ceil(y*4/52)), "모자랄 몫 %": round(100*short/l, 1), "보증 안 한 해 건수": round(inw), "교환 한 건 $": round(sw), "모듈 수리 한 건 $": round(rep), "교환으로 한 해 더 드는 $": round(inw*short/l*max(0, sw-rep))}
    out["재주문 점과 교환"] = rp
    out["거점 기사"] = hub; out["마지막 셈 H 거점 기사 [보통, 나쁨]"] = {n: dict(만달러=[round(x/1e4, 1) for x in v], 미국대당=us[n]) for n, v in tot.items()}
    out["가 안에서 한 가지만 바꾼 값 만$"] = {t: round(sum(Q[k]*sum(plan(k, m, s, sum(FEE[k])/2, 0)[:2]) for k in FEE)/1e4, 1) for t, (m, s) in {"고장률 1배": (1, .3), "새는 몫 100 %": (2, 1.)}.items()}
    json.dump(out, open(os.path.join(W.H, W.O, "recover.json"), "w"), ensure_ascii=False, indent=1); [print(k, v) for k, v in out.items()]
