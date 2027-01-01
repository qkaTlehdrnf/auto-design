"""서비스 부서) 누설 리콜에서 1영업일 방문에 드는 기사 수와 비용. python3 recall_leak.py. 비율은 모두 가정, 자료 없음.
첫 방문 (검지기 확인, 환기) 은 1.5배 출장비 + 공임 40분. 그다음 수리 40 %, 교환 30 %, 환급 30 % (낸 값 전액 + 회수). 환급 값은 warranty.R 의 price 를 씀 (캐나다=미국, 호주·영국=유럽 값)."""
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W
Q = dict(미국=4900, 캐나다=590, 한국=1310, 호주=1050, 유럽=450, 영국=1640); T = sum(Q.values())
RESP, DAY1, PER = .5, .3, 6     # 응하는 집, 그 가운데 첫날 전화, 기사 하루 방문
# 숙박 하루 집 하나 $ = 방 + 온 식구 식비 + 교통. 미국 방은 연방 출장 기준 113 $ (2027 회계연도, 세금 앞) 에 세금과 급한 예약을 더한 어림. 식비는 구매 권고 12-31 (한 사람 미국 50, 캐나다 45, 호주·유럽·영국 40, 한국 25), 식구 2~2.5명. 나머지는 가정
NI = dict(미국=150+125+20, 캐나다=130+113+20, 한국=70+55+15, 호주=130+100+20, 유럽=110+80+20, 영국=120+95+20)
def run(N):
    o = {}; tot = 0
    for k, (b, d) in W.M6.items():
        r = W.R[b]; old = dict(r); r.update(d); K = "히트펌프 모듈"
        first = r["visit"]*1.5 + r["lab"]*40; rep = W.call(K, r, 1, 0); new = W.call(K, r, 1, 1); ref = r["price"] + r["swap"]
        one = first + .4*rep + .3*new + .3*ref; n = N*Q[k]/T*RESP; c = n*one/1e4; tot += c
        o[k] = dict(응한_집=round(n), 첫날_기사=round(n*DAY1/PER, 1), 첫_방문=round(first), 한_집=round(one), 만달러=round(c, 1)); r.clear(); r.update(old)
    o["합_만달러"] = round(tot, 1); o["첫방문만_만달러"] = round(sum(v["응한_집"]*v["첫_방문"] for v in list(o.values()) if isinstance(v, dict))/1e4, 1); return o
if __name__ == "__main__":
    out = {str(N): run(N) for N in (500, 5000, 33500)}
    CALL = {"500": (2.6, 15), "5000": (7.6, 42), "33500": (40, 213)}      # 24시간 전화 대행, 만 $ (구매 12-31 어림, 견적 없음). 평소 대기 연 0.6만~2.2만 은 따로
    for N, v in out.items(): v["전화_더한_합_만달러"] = [round(v["합_만달러"]+c) for c in CALL[N]]
    # 숙박비 (인증 129절). 하룻밤 집 하나 $, 기다리는 밤 수는 가정. QA 합격 전에는 응한 집 모두, 뒤에는 조건이 안 맞는 60 %, 30 %
    NT = {"500": 2, "5000": 7, "33500": 14}
    for N, v in out.items():
        h = sum(v[k]["응한_집"]*NI[k] for k in NI)*NT[N]/1e4; v["숙박비_만달러 [모두, 60 %, 30 %]"] = [round(h*x, 1) for x in (1, .6, .3)]
    json.dump(out, open(os.path.join(W.H, W.O, "recall_leak.json"), "w"), ensure_ascii=False, indent=1)
    for N, v in out.items(): print(N); [print("  ", *x) for x in v.items()]
