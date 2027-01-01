"""서비스 부서 6) 부품별 가장 빠른 분해 순서와 작업 시간 (혼합 정수 최적화).
입력: out/block.json, block2.json, hp.json, plan.json (CAD 간섭 결과) + snap 폴더의 체결 목록. 환경 변수 SVC_OUT 로 결과 폴더를 고름 (out = 7 kg, out10 = 10 kg).
변수: 떼는 묶음, 빼는 경로, 푸는 체결, 순서. 목적: 떼고 다시 붙이는 시간 합 최소. python3 disasm.py <snap> [--mod]"""
import json, os, sys, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from groups import G, FLEX
S = sys.argv[1]; MOD = "--mod" in sys.argv
OUT = os.environ.get("SVC_OUT", "out"); R = lambda n: json.load(open(f"{OUT}/{n}.json"))
B, B2, HP, PL = R("block"), R("block2"), R("hp"), R("plan")
G = dict(G); G["HP모듈"] = G["HP모듈"] + G.pop("모듈덮개") + ["aux_fan_shroud"]; G["보조팬"] = ["aux_fan_120"]
of = {p: g for g, ps in G.items() for p in ps}
ARM_MIN = 1000   # 팔 통로를 스치는 정도(1000 mm3 미만)는 막힘으로 안 봄. 0.8 mm 외판을 가로지르면 약 3000
G["뒤칸막이"] = G["뒤칸막이"] + G.pop("베어링"); of = {p: g for g, ps in G.items() for p in ps}   # 베어링은 하우징에 든 채로 칸막이와 같이 움직임
MAP = {"모듈덮개": "HP모듈", "베어링": "뒤칸막이"}
fx = lambda s, g: frozenset({MAP.get(h, h) for h in s} - {g})
O = {g: set() for g in G}
for g, dd in B["block"].items():
    if g in ("HP모듈", "모듈덮개", "보조팬", "베어링"): continue
    for d, b in dd.items():
        if d != "-z": O[g].add(fx(b, g))
for g, o in B2.items():
    if g in ("HP모듈", "모듈덮개", "보조팬", "베어링"): continue
    for b in o.values(): O[g].add(fx(b, g))
for b in HP.values(): O["HP모듈"].add(fx({h for h, v in b.items() if not (h == "바닥" and "harness_drive_cover" in v)}, "HP모듈") - {"보조팬"})   # 12-28 19:0x CAD: 고압선 덮개가 바닥판 라벨 턱 (x445~458) 에 0.3 mm 걸림 -> 고친 것으로 계산
for r in PL:
    if r[2] == "나옴" and r[0] in ("드럼모터", "아이들러", "펌프", "주기판"): O[r[0]].add(frozenset(r[1]))
O["스냅링"].add(frozenset({"뒤판"})); O["보조팬"].add(frozenset({"오른옆판"}))
if "홀센서" in O: O["홀센서"].add(frozenset({"뒤판"}))   # 뒤에서 빼는 설계. 12-26 16:35 CAD 는 센서가 받침 Ø20 밖으로 1.75 mm 나와 구멍 Ø21 에 걸림 (설계에 고침 요청) -> 고친 것으로 계산. 물통은 STEP 으로 빠짐 (메시 오차로 걸림이 나옴, 설계 확인)
if OUT != "out": O["주기판"] |= {frozenset({w, "전기함덮개"}) for w in ("앞판+문", "왼옆판")}   # 격자 탐색이 놓친 길: 6 mm 들고 뒤로 3 mm 민 뒤 위로 (물받이 턱을 피함, 여유 약 1.2 mm, 12-26 확인)
if OUT != "out": O["앞칸막이"].add(frozenset({"물통", "윗판", "앞판+문"}))   # 앞으로 100 mm 당기고 오른쪽 9 mm 민 뒤 앞으로 (96 mm 전에는 롤러 받침이 오른옆판 턱에 걸림) (곧게 빼면 300 mm 에서 물통 가득 스위치가 왼옆판 앞 턱에 걸림. 12-27 02:22 CAD 에서 경로 확인)
if "hinge_tap_1" in of and os.path.exists(f"{S}/parts/kick_flap.stl"): O["앞판+문"] = {frozenset({"윗판", "물통", "카세트", "아래덮개"})}; O["물통"].add(frozenset()); O["윗판"].add(frozenset({"물통"})); O["전기함덮개"].add(frozenset({"앞판+문", "아래덮개", "물통"}))   # 12-28 20:4x CAD: 덮개+방열팬 묶음은 곧게 90 mm 들고 앞으로 (60 은 시리얼 관, 75 는 아래 덮개 자석에 걸림, 105 에서 앞 칸막이)   # 12-28 19:0x CAD: 앞판을 10 mm 올려야 혀가 풀리는데 윗판 앞 턱이 0.2 mm 위에 있어 윗판을 먼저 떼야 함. 실내 NTC 주머니 (바닥판 턱에 1 mm) 와 조작 받침 (오른옆판 턱에 0.3 mm) 걸림은 고친 것으로 계산
if MOD: G["송풍카트리지"] = []; O["송풍카트리지"] = {frozenset({"뒤판"})}
for g in O:
    o = [b for b in O[g] if "바닥" not in b]; O[g] = [b for b in o if not any(c < b for c in o)]
# 떼고 붙이는 시간 (s). 체결은 풀기+다시 조이기, 묶음은 들기+내려놓기+다시 맞추기, 전선·호스 분리·연결
T_F = lambda f: 45 if f["name"].startswith("bolt_roller") else 30 if f["d"] >= 6 else 20
HAND = {"윗판": 40, "뒤판": 60, "왼옆판": 80, "오른옆판": 80, "앞판+문": 120, "물통": 10, "아래덮개": 5, "린트필터": 10, "카세트": 15, "앞칸막이": 240, "드럼": 300, "뒤칸막이": 240, "뒤덕트": 90, "송풍기": 120,
        "HP모듈": 420, "드럼모터": 90, "모터받침": 60, "물통하우징": 60, "전기함": 90, "주기판": 120, "베어링": 420, "스냅링": 40, "송풍카트리지": 60, "홀센서": 30}
CONN = {"앞판+문": 2, "앞칸막이": 5, "뒤덕트": 1, "송풍기": 1, "송풍카트리지": 1, "HP모듈": 8,  "드럼모터": 1, "주기판": 10, "전기함": 2, "전기함덮개": 1, "보조팬": 1, "펌프": 2, "물통하우징": 2, "뒤판": 1, "홀센서": 1}
if os.path.exists(f"{S}/parts/drain_port_P.stl"): CONN["뒤판"] = 2; CONN["앞판+문"] = 3   # 12-27 14:3x CAD: 뒤판에 배수 이음 안쪽 호스 2, 실내 NTC 는 앞판으로
if os.path.exists(f"{S}/parts/hose_clip_3.stl"): CONN["왼옆판"] = 3   # 1727 CAD: 펌프 호스 걸이 4개가 왼옆판에 꽂힘 (걸이 4개를 뽑고 다시 꽂음 약 45 초로 어림)
fl = json.load(open(f"{S}/fasteners.json")); sn = json.load(open(f"{S}/snaps.json"))
if os.path.exists(f"{S}/parts/kick_flap.stl"):   # 12-28 D2 앞면: 체결 목록이 옛 이름 규칙으로 낸 것을 바로잡음. x540 탭은 CAD 에 없음, L/R_100 은 실제로 M4 T20 (설계 README)
    fl += [dict(next(s for s in sn if s["name"] == n), clamps=["front_panel"], thread_into=p, d=4) for n, p in (("scr_fp_L_100", "side_panel_L"), ("scr_fp_R_100", "side_panel_R"))]
    sn = [s for s in sn if s["name"] not in ("scr_fp_L_100", "scr_fp_R_100", "scr_fp_base_540") and not (os.environ.get("SVC_TOPTAB") == "0" and s["name"].startswith("scr_top_"))]   # 윗판 옆 탭 6개가 남는지는 설계 확인 대기 (SVC_TOPTAB=0 이면 없음)
FS = []
for f in fl:
    if f["kind"] == "nut": continue
    j = {of[p] for p in f["clamps"] + ([f["thread_into"]] if f["thread_into"] else []) if p in of}
    a = B["fast"].get(f["name"], dict(tool={}, arm={"-y": {}}))
    if f["name"] == "scr_top_lock" and f["axis"][1] > .5: a = dict(tool={"물통": 99}, arm={"-y": {}})   # 12-31 CAD: 앞판 Ø7 구멍으로 곧게 (날 Ø5 이하). 계산용 공구 Ø7 은 구멍과 같아 걸린 것으로 나옴
    reach = [a] + a.get("alt", [])   # 공구 길이별 (70, 40, 170 mm). 공통으로 막는 것만 tool, 길이마다 다른 것은 팔 통로 조건에 더함
    ex = set.intersection(*[set(fx(q["tool"], "")) for q in reach])
    arms = [fx([h for h, v in b.items() if v >= ARM_MIN], "") | (fx(q["tool"], "") - ex) for q in reach for b in q["arm"].values()]
    if len(j) > 1: FS.append(dict(n=f["name"], j=j, t=T_F(f), tool=ex - j if not (ex & j) else ex, arms=[b for b in arms if not any(c < b for c in arms)], below=f["axis"][2] > .5))
for q in FS:   # 12-27 14:3x CAD 에서만 필요 (15:0x CAD 부터 접지 받침이 모터 뒷면에 붙어 같이 나옴)
    if q["n"] == "scr_motor_earth": q["arms"] = [frozenset({"오른옆판"})]; q["tool"] = set(); q["t"] = 40
for s in sn:
    j = {of[p] for p in [s["part"]] + s["mates"] if p in of}
    if len(j) > 1: FS.append(dict(n=s["name"], j=j, t=12, tool=set(), arms=[frozenset()], below=s["name"].startswith("scr_fan_")))
if MOD: FS += [dict(n=f"scr_cart_{i}", j={"송풍카트리지", "송풍기"}, t=20, tool={"뒤판"}, arms=[frozenset({"뒤판"})], below=False) for i in range(4)]
def solve(target):
    gs = list(O); ix = {}; c = []; ub = []; integ = []
    def var(k, cost, hi, i=1): ix[k] = len(c); c.append(cost); ub.append(hi); integ.append(i)
    for g in gs:
        var(("x", g), HAND.get(g, 30) + 15 * CONN.get(g, 0), 1); var(("u", g), 0.001, 40, 0)
        for k in range(len(O[g])): var(("y", g, k), 0, 1)
    for i, f in enumerate(FS):
        var(("z", i), f["t"], 1); var(("tf", i), 0, 40, 0)
        for k in range(len(f["arms"])): var(("w", i, k), 0, 1)
    A = []; lo = []; hi = []
    def con(t, l, h):
        r = np.zeros(len(c))
        for k, v in t: r[ix[k]] += v
        A.append(r); lo.append(l); hi.append(h)
    M = 60
    for t in target: con([(("x", t), 1)], 1, 1)
    con([(("x", "바닥"), 1)], 0, 0) if ("x", "바닥") in ix else None
    for g in gs:
        if g == "바닥": continue
        con([(("y", g, k), 1) for k in range(len(O[g]))] + [(("x", g), -1)], 0, 0)
        for k, b in enumerate(O[g]):
            for h in b:
                con([(("y", g, k), 1), (("x", h), -1)], -9, 0); con([(("u", g), 1), (("u", h), -1), (("y", g, k), -M)], 1 - M, 1e4)
    for i, f in enumerate(FS):
        for g in f["j"]:
            if g == "바닥": continue
            con([(("z", i), 1), (("x", g), -1)], 0, 9); con([(("u", g), 1), (("tf", i), -1), (("x", g), -M)], 0.01 - M, 1e4)   # 체결을 먼저 품
        con([(("w", i, k), 1) for k in range(len(f["arms"]))] + [(("z", i), -1)], 0, 9)
        for h in f["tool"]:
            if h in f["j"]: continue
            con([(("z", i), 1), (("x", h), -1)], -9, 0); con([(("tf", i), 1), (("u", h), -1), (("z", i), -M)], 0.01 - M, 1e4)
        for k, a in enumerate(f["arms"]):
            for h in a - f["j"]:
                con([(("w", i, k), 1), (("x", h), -1)], -9, 0); con([(("tf", i), 1), (("u", h), -1), (("w", i, k), -M)], 0.01 - M, 1e4)
    r = milp(c, constraints=LinearConstraint(np.array(A), lo, hi), bounds=Bounds(0, ub), integrality=integ, options=dict(time_limit=20, mip_rel_gap=0.002))
    if r.x is None: return None
    x = r.x; rm = sorted([g for g in gs if x[ix["x", g]] > .5], key=lambda g: x[ix["u", g]]); zf = [FS[i] for i in range(len(FS)) if x[ix["z", i]] > .5]
    return dict(order=rm, groups=len(rm), fasteners=len(zf), minutes=round(r.fun / 60, 1), below=sum(f["below"] for f in zf), arm_blocked_by_own=[f["n"] for f in zf if f["tool"] & f["j"]])
T = {"응축수 펌프": ["펌프"], "주 기판": ["주기판"], "방열판 팬": ["전기함덮개"], "조작부 기판·문 스위치": ["앞판+문"], "드럼 벨트": ["앞칸막이"], "드럼 롤러 (2개)": ["앞칸막이"], "드럼 모터": ["드럼모터"], "아이들러": ["아이들러"],
     "드럼 뒤 베어링": ["뒤판", "스냅링"], "송풍기 모터·임펠러": ["송풍카트리지"] if MOD else ["송풍기"], "보조 팬": ["보조팬"], "린트하우징·수분 전극·드럼 출구 NTC": ["앞칸막이"], "드럼 입구 NTC": ["뒤판"], "앞 펠트 실": ["앞칸막이"], "뒤 펠트 실": ["드럼"], "밀봉 히트펌프 모듈": ["HP모듈"], "물통 하우징": ["앞칸막이"]}
if "홀센서" in O and OUT != "out": T["드럼 회전 센서"] = ["홀센서"]; T["온도 퓨즈·화재 NTC 한 벌"] = ["앞칸막이"]   # 오른쪽에서는 앞 펠트 실이 막음 (12-27 확인)
EXTRA = {"드럼 뒤 베어링": 420, "드럼 롤러 (2개)": 240, "린트하우징·수분 전극·드럼 출구 NTC": 90, "물통 하우징": 60, "드럼 벨트": 150, "앞 펠트 실": 240, "뒤 펠트 실": 240, "송풍기 모터·임펠러": 0 if MOD else 180, "드럼 모터": 90, "아이들러": 60, "밀봉 히트펌프 모듈": 300,
         **({} if OUT == "out" else {"주 기판": 60, "방열판 팬": 60})}   # 10 kg: 버스 표시등 꺼짐 + 전압 60 V 미만 확인 (QA 12-26)   # 벨트 걸기, 실 붙이기, 하우징 분해
if OUT != "out":   # 12-31 인증 108절: 오른 옆판을 떼거나 롤러·모듈을 바꾸면 옆판 구멍으로 흡입관 틈 확인 (덮개 풀기, 막대 네 번, 조이기, 접지. 약 3분 어림)
    for k in ("보조 팬", "드럼 모터", "아이들러", "드럼 롤러 (2개)", "밀봉 히트펌프 모듈"): EXTRA[k] = EXTRA.get(k, 0) + 180
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as po: res = dict(zip(T, po.map(solve, T.values(), chunksize=1)))
    for k, r in res.items():
        if r: r["minutes"] = round(r["minutes"] + EXTRA.get(k, 0) / 60, 1)
        print(k, r)
    json.dump(res, open(f"{OUT}/disasm{'_mod' if MOD else ''}.json", "w"), indent=1, ensure_ascii=False)
