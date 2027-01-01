"""서비스 부서) 저압 스위치 (인증 155절) 가 E31 로 막을 때의 전화·방문·숙박과 비용. 판매 한 해분 (9,940대) 이 10년 동안 내는 만 $. python3 e31_switch.py
비율은 모두 가정, 자료 없음. 누설 10년 비율과 고장률 배수는 recover.py 와 같음 (보통 2배, 나쁨 3배).
고객 혼자 있는 집에서 뜨는 E31 = (가) 누설 가운데 기사가 오기 전에 스위치까지 간 몫 (나) 선·커넥터 끊김 (전장이 가르지 못할 때만) (다) 스위치 몸통 고장 (라) 운전 중 헛열림.
인증 186절 (2027-01-01): 운전 중 30초 열림은 확인 없이 바로 E31 → (라) 는 그대로 E31 로 셈 (나쁨 해마다 0.10 %, 84집, 합 22.4만 $. 0.30 % 면 250집, 67.3). 스위치는 회로에 땜이라 (다) 는 모듈 교체. 가스 확인 방문 = 출장비 + 45분. 밤·주말에 부르면 출장비 절반을 더함."""
import json, os, sys
sys.dont_write_bytecode = True; os.environ.setdefault("SVC_OUT", "out10")
import warranty as W, recall_leak as L
from recover import leak, B, HP, FEE
Q, NI, T = L.Q, L.NI, L.T; yr = lambda a, b: sum(.96**(y-1) for y in range(a, b+1)); out = {}; U = {}
C = {  # reach 누설이 스위치까지 간 몫, wire·sw·fo 해마다 %, night 밖에서 지내는 집 몫과 밤, 다시 2차 밤, off 밤·주말 몫, call 전화 분, fire 신고하는 몫·청구 몫·한 번 $
 "보통": dict(m=2, reach=.5, wire=.03, sw=.01, fo=0., n1=.49, d1=1.5, n2=.2, d2=2, off=.3, call=20, fire=(.3, .1, 500), tech_x=1),
 "나쁨": dict(m=3, reach=1., wire=.15, sw=.05, fo=.10, n1=1., d1=3, n2=.5, d2=5, off=1., call=40, fire=(1., .3, 1000), tech_x=2)}
CASES = {(n if g == 0 else n+" (선 끊김을 따로 가림)"): dict(c, split=g) for n, c in C.items() for g in (0, 1)}   # 인증 155-4절: 전장이 저항으로 가르면 선 끊김은 E31 이 아닌 보통 고장 번호
# 법률 45절: 소방 출동비를 청구하는 시장만. (보통, 나쁨) = (신고한 집 가운데 청구 몫, 한 번 $). 미국 1,000 = 집 안 가스 누출 소방차 한 대 시간당 932 (한 도시 조례), 캐나다 280 = 389 CAD, 호주 760 = (592 + 581 x 1시간) AUD, 1시간 넘는 몫. 청구 몫은 모두 가정, 환율 0.72 / 0.65 어림. 영국·한국 0
BILL = dict(미국=((.1, 500), (.3, 1000)), 캐나다=((.1, 280), (.5, 280)), 호주=((.1, 760), (.5, 760)), 유럽=((0, 0), (.1, 1000)), 영국=((0, 0), (0, 0)), 한국=((0, 0), (0, 0))); F = {}
for n, c in CASES.items():
    s = dict(E31_집=0, 누설=0, 선=0, 스위치=0, 헛열림=0, 기사점검_E31=0); v = dict(숙박=0, 무료확인_누설아님_보증뒤=0, 보증안_선=0, 보증안_스위치와_헛열림=0, 안전규칙_모듈_보증뒤=0, 선고침_보증뒤=0, 안전규칙_모듈_회수=0, 밤주말_웃돈=0, 전화=0, 신고_출동비=0)
    for k in Q:
        r = dict(W.R[B[k]]); r.update(W.M6[k][1]); q = Q[k]; h = HP[k]; a10, aw = yr(1, 10), yr(1, h)
        lk = leak(10, c["m"])*c["reach"]; w, x, f = (c[i]/100 for i in ("wire", "sw", "fo")); e = 0. if c["split"] else w; al = lk+(e+x+f)*a10; tech = leak(10, c["m"])*c["tech_x"]-lk
        for i, z in zip(("E31_집", "누설", "선", "스위치", "헛열림", "기사점검_E31"), (al, lk, e*a10, x*a10, f*a10, tech)): s[i] += q*z
        vis = r["visit"]+r["lab"]*45
        v["숙박"] += q*NI[k]*(al*(c["n1"]*c["d1"]+c["n2"]*c["d2"])+tech*c["n2"]*c["d2"])
        v["무료확인_누설아님_보증뒤"] += q*(w+x+f)*(a10-aw)*vis
        v["보증안_선"] += q*w*aw*(vis+r["lab"]*20+3)
        mc = W.call("히트펌프 모듈", r, 1, 1); v["보증안_스위치와_헛열림"] += q*(x+f)*aw*mc; fee = FEE[k][1] if n.startswith("나쁨") else sum(FEE[k])/2; md = W.call("히트펌프 모듈", r, 1, 0)+r["lab"]*20
        # 인증 155-6절: 켜기 전·운전 중 E31 은 지금 닫힘이어도 모듈 교체. 법률 44-7절: 거둔 모듈이 멀쩡하거나 스위치·선 고장이면 보증 뒤에도 회사 (모듈, 공임, 냉매 점검, 회수). md = 집에서 모듈만 교체 (부품, 공임, 둘째 방문, 15 % 는 끝내 교환) + 점검 20분. 첫 방문 vis 는 무료확인 줄에 있어 뺌. 누설로 확인된 집은 여기 없음 (누설 10년 약속 쪽)
        v["안전규칙_모듈_보증뒤"] += q*(x+f)*(a10-aw)*(md-vis); v["선고침_보증뒤"] += q*w*(a10-aw)*(r["lab"]*40+3); v["안전규칙_모듈_회수"] += q*(x+f)*a10*fee
        if n in C: U.setdefault(k, []).append([round(md), round(mc)])
        v["밤주말_웃돈"] += q*al*c["off"]*r["visit"]*.5
        v["전화"] += q*al*c["call"]*1.2
        bs, bv = BILL[k][n.startswith("나쁨")]; v["신고_출동비"] += q*al*c["fire"][0]*bs*bv; F.setdefault(n, {})[k] = [round(q*al), round(q*al*c["fire"][0]*bs, 1), round(q*al*c["fire"][0]*bs*bv/1e4, 2)]
    s = {k: round(z) for k, z in s.items()}; v = {k: round(z/1e4, 2) for k, z in v.items()}
    out[n] = dict(건수=s, 만달러=v, 숙박_뺀_합=round(sum(z for k, z in v.items() if k != "숙박"), 1), 모두_합=round(sum(v.values()), 1), 대당=round(sum(v.values())*1e4/T, 1), 한해_대수당=round(s["E31_집"]/T*100, 2)); print(n, json.dumps(out[n], ensure_ascii=False))
# 누설 비용 세 안 (지금 카드 값) 에 더함: E31 방문은 어느 안이든 무료 → 누설이 아니었던 확인 방문과 밤·주말 웃돈만. 누설로 확인된 방문은 이미 세 안에 있음
for n, c in C.items():
    y = lambda g: round(sum(Q[k]*(leak(1, c["m"])*c["reach"]+((0 if g else c["wire"])+c["sw"]+c["fo"])/100) for k in Q)); out["첫해 E31 집 "+n] = [y(0), y(1)]; print("첫해 E31 [끊김 포함, 가림]", n, y(0), y(1))
add = {n: out[n]["만달러"]["무료확인_누설아님_보증뒤"]+out[n]["만달러"]["밤주말_웃돈"] for n in C}
for p, (a, b) in {"가": (19.2, 48.4), "가+": (21.4, 59.4), "나": (22.9, 65.0)}.items(): out["안 "+p] = [round(a+add["보통"], 1), round(b+add["나쁨"], 1)]; print(p, out["안 "+p])
# 법률 44-8절: 보증 뒤 E31 에서 모듈 값을 받는 두 방식. 가 = 검사 뒤 청구 (누설이면 고객이 냄, 고치는 집 30 %, recover.FIX). 나 = 그 자리에서 가름 (스위치 닫힘 + 가스 0 이면 그날 무료로 정하고, 나중에 누설이어도 안 받음).
# 나 에서 회사가 더 내는 것 = 누설인데 그 자리에서 닫힘 + 0 인 집 (몫 cz 는 자료 없음: 보통 35 % = 새기가 멎음 70 % x 스위치 닫힘 절반, 나쁨 70 %). 무료면 모두 고친다고 봄. 모듈·공임 + 폐가전 대신 업체 회수. 다 = 까닭을 따지지 않고 모두 무료 (cz 1)
pay = {}
for n, c in C.items():
    cz = .35 if n == "보통" else .7; h = {}
    for lab, z in (("나", cz), ("다", 1.)):
        num = tot = 0
        for k in Q:
            r = dict(W.R[B[k]]); r.update(W.M6[k][1]); vis = r["visit"]+r["lab"]*45; fee = FEE[k][1] if n == "나쁨" else sum(FEE[k])/2
            x = Q[k]*(leak(10, c["m"])-leak(HP[k], c["m"]))*c["reach"]*z; num += x; tot += x*(U[k][0][0]-vis+.7*fee)
        h[lab] = [round(num), round(tot/1e4, 1)]
    pay[n] = h
out["보증 뒤 모듈 값: 검사 뒤 청구보다 더 드는 것 [집, 만$]"] = pay; print(pay)
# 법률 44-9절: 호주·퀘벡은 보증 뒤 누설 수리도 법으로 무료일 수 있음. 위험 줄 = 그 시장의 보증 뒤 누설 집 (E31 로 뜬 것만이 아니라 모두) 을 전부 무료로 고침. 퀘벡은 따로 나눈 물량이 없어 캐나다 모두를 위쪽 끝으로 봄
law = {k: [round(Q[k]*(leak(10, m)-leak(HP[k], m))*(U[k][0][0]-W.R[B[k]]["visit"]-W.R[B[k]]["lab"]*45+.7*FEE[k][i])/1e4, 2) for i, m in enumerate((2, 3))] for k in ("호주", "캐나다")}
out["법정 권리 위험 만$ [보통, 나쁨]"] = law; print(law)
# 법률 44-10절: 유료일 수 있는 집 (스위치 열림이나 가스) 이 결정을 미룰 때. 미루는 몫 20 / 50 %, 보관 한 달 10 / 30 $, 알림 글·기록 20분 은 모두 가정. 제품째는 90일 뒤 집에 돌려주는 운송까지 들어 있음 (법률 44-11절). 거절 = 유료일 수 있는 집의 5 / 10 % (가정), 다시 찾아가기 3번 + 전화나 글 7번 (주마다 4, 30일, 3달, 1년; 한 번 10분, 우편 5 $) (인증 160절). swap 은 집까지 배송 + 같은 방문 회수 (옮기기와 되가져오기를 각각 한 번으로 봄)
# 모듈만 떼기에 막이 판 달고 떼기 13 / 20분 (나사 아홉, 아홉 자리 (인증 200절, 한 개 더하는 시간은 어림 안) 당기기, 돌림쇠 세기, 접지 재기, 어림), 판·빈 받침·표 한 벌 27 / 56 $ (구매 어림 2027-01-01, 다시 쓰지 않음, 견적 없음) 을 더함 (2027-01-01 디자인 막이 판)
# 제품째 = 옮기기 + 90일 보관 + 가스 비우기 (업체) + 문 떼고 달기 30분 + 되가져오기. 모듈만 = 모듈만 떼어 회수하고 건조기는 집에 둠: 떼기 60분 + 다시 오는 방문 + 문 떼고 다시 달아 시험 30분 (인증 162절, 모든 집으로 봄) (회수비는 어느 쪽이든 듦)
keep = {}
for i, n in enumerate(C):
    c = C[n]; cz, sh, rent = ((.35, .2, 10), (.7, .5, 30))[i]; num = a1 = a2 = rf = nr = 0; rj = (.05, .1)[i]
    for k in Q:
        r = dict(W.R[B[k]]); r.update(W.M6[k][1]); x = Q[k]*(leak(10, c["m"])-leak(HP[k], c["m"]))*c["reach"]*(1-cz)*sh; num += x
        a1 += x*(2*r["swap"]+3*rent+r["lab"]*50); a2 += x*(r["visit"]+r["lab"]*(110+(13, 20)[i])+(27, 56)[i]); z = x/sh*rj; nr += z; rf += z*(3*(r["visit"]+r["lab"]*20)+7*(r["lab"]*10+5))
    keep[n] = dict(집=round(num), 제품째_만=round(a1/1e4, 2), 모듈만_만=round(a2/1e4, 2), 거절_집=round(nr, 1), 거절_다시방문_만=round(rf/1e4, 2), 한_집=[round(a1/num), round(a2/num)])
out["결정 미룸"] = keep; print(keep); print({k: W.M6[k][1].get("swap", W.R[B[k]]["swap"]) for k in Q})
out["소방 출동비 [E31 집, 청구 건, 만$]"] = F; print(F)
out["한 대 $ [집에서 모듈만, 제품째 교환] (보통, 나쁨)"] = U; print(U)
json.dump(out, open(os.path.join(W.H, W.O, "e31_switch.json"), "w"), ensure_ascii=False, indent=1)
