"""조립 시간 추정 (Boothroyd-Dewhurst 식 단순화, 한국 라인 기준).
나사 시간 = 집기·위치 + 체결 (자동 공급 전동 드라이버). 방향별 가중: 위에서 아래 4.5 s, 앞뒤 6.5 s, 옆 7.5 s, 아래에서 위 11 s, 너트 +5 s.
스냅 핀 2.5 s, 판금 걸림 탭 3 s, 클린칭은 부분조립 프레스 3 s.
부품 다루기: 부품당 4 s (1 kg 넘거나 300 mm 넘으면 7 s, 표준 전선·호스 6 s).
시험·충전·포장 등 나사·부품 밖의 시간은 구매 보고서 52 분에서 기준 설계 계산값을 뺀 나머지로 고정한다.
실행: python3 dfa.py [기준 fasteners.json] -> out/dfa.json"""
import json, os, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out")
T_AX = {(0, 0, -1): 4.5, (0, 1, 0): 6.5, (0, -1, 0): 6.5, (1, 0, 0): 7.5, (-1, 0, 0): 7.5, (0, 0, 1): 11.0}
T_KIND = dict(snap=2.5, clinch=3.0)
BASE_MIN = 52.0
# 밀봉 히트펌프 모듈 (12-22): 이 단계의 부품·체결은 공급사 작업. 라인은 모듈 한 번 내리기 (호이스트, 25 s) + 받침판 나사 (scr_pal_*).
MODULE_STEPS = {1.7, 1.8, 2, 3, 4, 4.5, 5, 10}
LINE_IN_MODULE_STEP = ("scr_pal_",)
BOUGHT_STEPS = {26}          # 문 묶음 완성품 구매 (12-22): 라인은 문 하나 걸기 10 s
BOUGHT_IN_LINE = ("scr_dleaf_",)   # 문 쪽 경첩 날개 나사는 공급사 작업, 경첩 핀은 27 단계 (라인)
# 구매 내역 (12-22, 추정): 냉매 경납 10곳 5.8 분 + 진공·충전·헬륨 시험 작업 약 3 분 (주행 성능 시험 3 분은 라인에 남김)
REFRIG_MIN_REMOVED = 5.8 + 3.0 + 2.0 + 1.5   # + 포장·라벨 4 -> 약 2.5 분 (뒤판 인쇄, 트레이+슬리브, 구매 12-22 어림)
# (위 2.0 분 = 주행 시험 3 -> 1 분, 모듈 공급사 전수 운전 시험 조건, QA 12-22)

def fast_time(fs, snaps):
    t = 0.0; by = collections.Counter()
    for f in fs:
        if f["kind"] == "nut":
            t += 5.0; by["너트"] += 5.0; continue
        ax = tuple(int(round(a)) for a in f["axis"])
        dt = T_AX.get(ax, 8.0); t += dt; by[str(ax)] += dt
    for s in snaps:
        dt = T_KIND[s["kind"]]; t += dt; by[s["kind"]] += dt
    return t, by

def part_time(parts):
    t = 0.0
    for n, p in parts.items():
        bb = p.get("bbox", [0, 0, 0]); m = p.get("mass_kg") or 0
        t += 7.0 if (m > 1 or max(bb) > 300) else (6.0 if n.startswith(("hose_", "harness", "pipe_", "wire")) else 4.0)
    return t

parts = json.load(open(os.path.join(OUT, "parts.json")))
fs = json.load(open(os.path.join(OUT, "fasteners.json")))
sn = json.load(open(os.path.join(OUT, "snaps.json"))) if os.path.exists(os.path.join(OUT, "snaps.json")) else []
args = [a for a in sys.argv[1:] if not a.startswith("--")]
base_fs = json.load(open(args[0])) if args else None
tp_all = part_time(parts); tf_all, _ = fast_time(fs, sn)
mod = "--module" in sys.argv
if mod:
    parts = {n: p for n, p in parts.items() if p["step"] not in MODULE_STEPS}
    fs = [f for f in fs if f["step"] not in MODULE_STEPS or f["name"].startswith(LINE_IN_MODULE_STEP)]
    sn = [x for x in sn if x["step"] not in MODULE_STEPS]
    parts = {n: p for n, p in parts.items() if p["step"] not in BOUGHT_STEPS}
    fs = [f for f in fs if f["step"] not in BOUGHT_STEPS and not f["name"].startswith(BOUGHT_IN_LINE)]
    sn = [x for x in sn if x["step"] not in BOUGHT_STEPS]
tp = part_time(parts) + (25.0 + 10.0 if mod else 0.0)
tf, by = fast_time(fs, sn)
res = dict(parts=len(parts), screws=sum(1 for f in fs if f["kind"] != "nut"), nuts=sum(1 for f in fs if f["kind"] == "nut"),
           snaps=sum(1 for s in sn if s["kind"] == "snap"), tabs_clinch=sum(1 for s in sn if s["kind"] == "clinch"),
           part_min=round(tp / 60, 1), fastening_min=round(tf / 60, 1), fastening_by_s={k: round(v) for k, v in by.items()})
if base_fs is not None:
    tb, _ = fast_time(base_fs, [])
    other = BASE_MIN - (part_time(json.load(open(os.path.join(OUT, "parts.json")))) + tb) / 60
    if mod:
        other -= REFRIG_MIN_REMOVED
    res.update(base_fastening_min=round(tb / 60, 1), other_fixed_min=round(other, 1),
               total_min=round((tp + tf) / 60 + other, 1), saved_min=round((tb - tf) / 60, 1))
res["mode"] = "밀봉 모듈 (공급사 작업 제외)" if mod else "전부 라인"
json.dump(res, open(os.path.join(OUT, "dfa_module.json" if mod else "dfa.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False, indent=1))
