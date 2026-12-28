"""고해상도 건조 시험 캠페인 (sim2: 관 단위 열교환기 + 모세관·충전량 사이클 + 빨래 30 덩어리).

A. EU 2023/2534 / EN 61121 정격 시험: 면 표준 프로그램, 23 C / 55 %, 처음 수분 60 % -> 0 %.
   정격 부하 7 kg 3회 + 반부하 3.5 kg 4회 (빨래 배치를 바꾼 반복 = seed). 가중 평균은 (3 x 전부하 + 4 x 반부하) / 7.
B. 미국 DOE 10 CFR 430 부록 D2 비슷한 조건: 3.83 kg (8.45 lb) 표준 천, 57.5 % -> 자동 종료, 23.9 C / 50 %.
C. 이상·한계 조건: 더운 방 35 C, 추운 방 10 C, 전압 198 / 253 V, 필터 막힘 (린트 80 % + 스펀지 50 %),
   보조 냉각팬 고장 (35 C), 냉매 부족 70 %, 과충전 110 %, 응축기 먼지 (공기 쪽 열전달 -30 %), 공기 누설 15 % / 30 %,
   다림질 건조 (12 % 종료).
실행: python3 campaign.py [병렬 수] -> out/campaign.json
"""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CASES = []
for k in range(3):
    CASES.append(dict(group="EU", name=f"EU 면 정격 7 kg #{k+1}", load=7.0, seed=k))
for k in range(4):
    CASES.append(dict(group="EU", name=f"EU 면 반부하 3.5 kg #{k+1}", load=3.5, seed=10 + k))
CASES.append(dict(group="DOE", name="DOE D2 3.83 kg", load=3.83, X0=0.575, T_amb=23.9, RH_amb=0.50, seed=20, Xend=0.02))
for c in [dict(name="더운 방 35 C", T_amb=35.0, RH_amb=0.45), dict(name="추운 방 10 C", T_amb=10.0, RH_amb=0.70),
          dict(name="저전압 198 V", volt=198.0), dict(name="고전압 253 V", volt=253.0),
          dict(name="필터 막힘 (린트 80 % + 스펀지 50 %)", lint=0.8, sponge=0.5),
          dict(name="보조 냉각팬 고장 + 35 C", aux_ok=False, T_amb=35.0, RH_amb=0.45),
          dict(name="냉매 부족 70 % (98 g)", charge_f=0.70), dict(name="과충전 110 % (154 g)", charge_f=1.10),
          dict(name="응축기 먼지 (공기 쪽 -30 %)", foul_c=0.70), dict(name="공기 누설 15 %", f_leak=0.15),
          dict(name="공기 누설 30 %", f_leak=0.30), dict(name="다림질 건조 12 % 종료", Xend=0.12)]:
    c.update(group="이상·한계", seed=30 + len(CASES))
    CASES.append(c)

IMP = dict(aux_nat=0.0005, fan_pf=0.70, drum_motor_W=75.0, f_leak=0.03)
CASES += [dict(group="개선안", name="개선안 7 kg", load=7.0, seed=0, **IMP), dict(group="개선안", name="개선안 3.5 kg", load=3.5, seed=10, **IMP),
          dict(group="개선안", name="보조 응축기 덮개만 7 kg", load=7.0, seed=0, aux_nat=0.0005)]

def one(c):
    from sim2 import run
    kw = {k: v for k, v in c.items() if k not in ("group",)}
    t = time.time()
    try:
        r, log = run(trace=True, **kw)
    except Exception as ex:
        return dict(name=c["name"], group=c["group"], error=repr(ex))
    r["group"] = c["group"]; r["trace"] = log
    print(c["name"], r["time_min"], r["energy_kWh"], r["Cw_pct"], round(time.time() - t), flush=True)
    return r

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    only = sys.argv[2] if len(sys.argv) > 2 else None
    cs = [c for c in CASES if (only is None or c["group"] == only)]
    with Pool(n) as p:
        res = p.map(one, cs, chunksize=1)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "campaign.json")
    old = json.load(open(out)) if os.path.exists(out) else []
    names = {r["name"] for r in res}
    res = [r for r in old if r["name"] not in names] + res
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False, default=float)
