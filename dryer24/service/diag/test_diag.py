"""고장을 하나씩 넣어 코드가 맞는지 본다. 냉매 회로는 특징표(sig.json) + NTC 오차 ±1 K 의 모든 최악 조합(32개), 전기 쪽은 어림 문턱의 논리 확인."""
import ctypes as C, json, math, itertools, subprocess, os, sys
MID = "--old" not in sys.argv   # 응축 NTC 자리: 기본 중간 관, --old 출구 관
D = os.path.dirname(os.path.abspath(__file__)); subprocess.check_call(["gcc", "-std=c99", "-Wall", "-Wextra", "-O2", "-shared", "-fPIC", f"-DCOND_NTC_MID={int(MID)}", "-o", "/tmp/libdiag.so", f"{D}/hp_diag.c", "-lm"])
L = C.CDLL("/tmp/libdiag.so"); f, u = C.c_float, C.c_uint8
class I(C.Structure): _fields_ = [("t0", f * 9), ("cold", u), ("v_in", f), ("ipm_fault", u), ("door_closed", u), ("tank_full", u), ("float_moved", u), ("hp_switch_ok", u), ("hp_tripped", u), ("pump_mA", f), ("drum_rpm_pct", f), ("drum_W", f), ("drum_accel_pct", f), ("drum_hall_ok", u), ("blow_rpm_pct", f), ("blow_W", f), ("ipm_fan_pct", f), ("aux_fan_mA", f), ("comp_rpm_pct", f), ("comp_W", f), ("t", f * 9), ("charge_g", f), ("mo", f), ("ms", f)]
class O(C.Structure): _fields_ = [("code", u * 8), ("n", u), ("sh", f), ("x", f), ("dt", f), ("s", f), ("skip", u)]
SIG = json.load(open(f"{D}/sig_d5.json")); sig = SIG["140"]   # 새 증발기, 냉매량마다 정상이 다름
def temps(s, Ta):  # 센서가 읽는 값: 증발기 입구 관 = 증발 온도, 흡입 = +과열도
    return [s["Tair_out"], s["Tair_in"], s["Tair_in"], s["Te"], s["Te"] + s["SH"], s["Tc"] if MID else s["Tliq"], s["Tdis"], Ta, Ta + 15]
BASE = dict(t0=[23.0] * 9, cold=1, v_in=230, ipm_fault=0, door_closed=1, tank_full=0, float_moved=1, hp_switch_ok=1, hp_tripped=0, pump_mA=350, drum_rpm_pct=100, drum_W=45, drum_accel_pct=100, drum_hall_ok=1, blow_rpm_pct=100, blow_W=64, ipm_fan_pct=100, aux_fan_mA=250, comp_rpm_pct=100, comp_W=276, t=temps(sig["정상"]["실내 35"], 35), charge_g=140, mo=2e7, ms=5e4)
def go(**k):
    d = {**BASE, **k}; i = I(); 
    for n, v in d.items(): setattr(i, n, (f * 9)(*v) if n in ("t0", "t") else v)
    o = O(); L.hp_diag(C.byref(i), C.byref(o)); return list(o.code)[:o.n]
nan = float("nan"); N = ["드럼 입구 공기", "드럼 출구 공기", "화재 감지", "증발기 입구 관", "흡입관", "응축기 출구 관", "토출관", "실내", "구동 소자"]
def t0(i, v): x = [23.0] * 9; x[i] = v; return x
T = [("정상", {}, [])] + [(f"NTC 단선: {n}", dict(t0=t0(i, nan)), [10 + i]) for i, n in enumerate(N)] + [(f"NTC 8 K 어긋남: {n}", dict(t0=t0(i, 31.0)), [10 + i]) for i, n in enumerate(N)] + [
 ("전원 80 V", dict(v_in=80), [40]), ("문 스위치 열림", dict(door_closed=0), [3]), ("구동 소자 고장", dict(ipm_fault=1), [41]), ("물통 가득", dict(tank_full=1), [2]), ("플로트 걸림", dict(tank_full=1, float_moved=0), [28]),
 ("수분 전극 오염(항상 젖음)", dict(mo=1e5), [19]), ("수분 전극 단선", dict(ms=1e7), [19]), ("펌프 단선", dict(pump_mA=2), [20]), ("펌프 걸림", dict(pump_mA=1300), [21]), ("벨트 끊어짐", dict(drum_accel_pct=14, drum_hall_ok=0), [22]), ("드럼 회전 감지 고장", dict(drum_hall_ok=0), [47]), ("닳은 펠트 빈 드럼 가속 46 %", dict(drum_accel_pct=46), []), ("빈 드럼, 정속 전력만 낮음", dict(drum_W=12), []),
 ("드럼 걸림", dict(drum_rpm_pct=5, drum_W=110, drum_hall_ok=0), [23]), ("드럼 모터 고장", dict(drum_rpm_pct=0, drum_W=3, drum_hall_ok=0), [24]), ("송풍기 고장", dict(blow_rpm_pct=0, blow_W=2), [25]), ("방열판 팬 고장", dict(ipm_fan_pct=0), [26]), ("보조 팬 고장", dict(aux_fan_mA=0), [27]),
 ("고압 스위치 열림 (운전 중 작동 기록)", dict(hp_switch_ok=0, hp_tripped=1), [35]), ("고압 스위치 열림 (기록 없음)", dict(hp_switch_ok=0), [36]), ("압축기 안 돎", dict(comp_rpm_pct=0, comp_W=5), [30]), ("송풍기 고장 + 압축기 정상", dict(blow_rpm_pct=0, blow_W=2), [25])]
res = []; bad = 0
for n, k, w in T:
    g = go(**k); ok = g == w; bad += not ok; res.append(dict(case=n, want=w, got=g, ok=ok))
    if not ok: print("틀림", n, w, g)
E1 = {"정상": 0, "정상 충전 +4%": 0, "정상 풍량 -10%": 0, "냉매 -15%": 31, "냉매 -30%": 31, "냉매 -45%": 31, "모세관 막힘 (안지름 -10%)": 32, "모세관 막힘 (안지름 -20%)": 32, "풍량 -35%": 1, "풍량 -55%": 1}
ref = []; E1["증발기 한 회로 막힘"] = 0
for ch, n, w in [(c, n, w) for c in SIG for n, w in E1.items()]:
    for a, Ta in (("실내 23", 23), ("실내 35", 35)):
        s = SIG[ch].get(n, {}).get(a)
        if not s or not s.get("ok"): ref.append(dict(g=ch, case=n, air=a, result="계산 안 풀림")); continue
        b = temps(s, Ta); hit = 0; wrong = 0; tot = 0
        q = {"풍량 -35%": .72, "풍량 -55%": .55, "정상 풍량 -10%": .93}.get(n, 1)
        for e in itertools.product((-1, 1), repeat=6):
            t = list(b)
            for i, d in zip((0, 1, 3, 4, 5, 6), e): t[i] += d
            g = go(t=t, blow_W=64 * q, charge_g=float(ch)); tot += 1; g0 = g[0] if g else 0; hit += g0 == w; wrong += g0 not in (w, 0)
        g = go(t=b, blow_W=64 * q, charge_g=float(ch)); ref.append(dict(g=ch, case=n, air=a, want=w, nominal=g, corners_hit=hit, corners_wrong=wrong, corners=tot, SH=s["SH"], S=round(s["SH"] + s["Tdis"] - s["Tc"], 1), X=round((s["Tc"] if MID else s["Tliq"]) - s["Tair_in"], 1), dT=round(s["Tair_out"] - s["Tair_in"], 1)))
for ch in SIG:   # 냉매량을 모를 때: E31 이 나오면 안 되고, 판정 안 함 표시가 서야 함
    for n in SIG[ch]:
        g = go(t=temps(SIG[ch][n]["실내 35"], 35), charge_g=0); assert 31 not in g, (ch, n, g)
# 필터 번호 (1) 는 온도와 방 온도로 나오면 안 됨 (LAW-29): 송풍 전력이 정상이면 어떤 온도에서도 H01 없음
for dt in range(0, 40, 2):
    for Ta in range(5, 46, 5):
        for w, want in ((64, False), (46, True)):
            t = temps(sig["정상"]["실내 35"], Ta); t[0] = t[1] + dt; assert (1 in go(t=t, blow_W=w)) == want, (dt, Ta, w)
for r in ref: print(r)
print(f"단일 고장 {len(T)}건 중 {len(T) - bad}건 맞음"); json.dump(dict(single=res, refrigerant=ref), open(f"{D}/test_diag{"" if MID else "_old"}.json", "w"), indent=1, ensure_ascii=False)
