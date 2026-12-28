#!/usr/bin/env python3
"""부품표 (chip_bom.csv) 의 센서와 저항 값에서 펌웨어 상수 sensor_const.h 를 만듦 (QA 규칙 12-27).
  python3 gen_sensor.py           만들기 (부품표를 바꾼 뒤)
  python3 gen_sensor.py --check   다르면 종료 코드 1. 펌웨어 빌드의 첫 단계로 부를 것
부품표 칸: 기능 = "[이름] ...", 부품의 첫 값 = 저항 ("1 kΩ", "24.9 kΩ"), NTC 는 "10 kΩ, B 3977"."""
import csv, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); FW = os.path.normpath(H + "/../.."); BOM = H + "/chip_bom.csv"
LIVE = os.path.normpath(FW + "/../../electronics/chip_bom.csv")     # 프로젝트 폴더에서 돌 때만 있음
NEED = ("NTC_AIR", "RUP_AIR", "NTC_DIS", "RUP_DIS", "NTC_SHELL", "RUP_SHELL", "DIV_SHELL_T", "DIV_SHELL_M", "DIV_SHELL_B", "NTC_IPM", "RUP_IPM",
        "NTC_OUT", "RUP_OUT", "NTC_WIND", "RUP_WIND", "DIV_WIND_T", "DIV_WIND_M", "DIV_WIND_B")
def die(m): print("불합격 센서 상수: " + m); sys.exit(1)
def read(path):
    d = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        m = re.match(r"\[(\w+)\]", r["기능"])
        if not m: continue
        k, p = m[1], r["부품"]
        v = re.match(r"([\d.]+) (k?)Ω", p); b = re.search(r"B (\d+)", p)
        if not v: die(f"{k}: 저항 값을 못 읽음 ({p})")
        if k in d: die(f"{k} 가 부품표에 두 번")
        if k.startswith("NTC") and not b: die(f"{k}: B 상수가 없음")
        d[k] = (float(v[1]) * (1000 if v[2] else 1), int(b[1]) if b else 0)
    miss = [k for k in NEED if k not in d]; extra = [k for k in d if k not in NEED]
    if miss or extra: die(f"부품표에 없음 {miss}, 모르는 이름 {extra}")
    return d
def header(d):
    L = ["// 자동으로 만든 파일. 손으로 고치지 말 것. 부품표 chip_bom.csv 의 [이름] 줄 -> ext/electronics/gen_sensor.py", "#pragma once"]
    for k in NEED:
        L.append(f"#define {k}_OHM {d[k][0]:.1f}f")
        if d[k][1]: L.append(f"#define {k}_B {d[k][1]:.1f}f")
    return "\n".join(L) + "\n"
def temp(d, n, r, up=None): R = d["RUP_" + n][0] * r / (1 - r); return 1 / (1 / 298.15 + math.log(R / d["NTC_" + n][0]) / d["NTC_" + n][1]) - 273.15
def physics(d):
    """값이 서로 맞기만 하고 함께 틀린 경우를 잡음: 펌웨어의 단선·단락 한계와 하드웨어 비교기 문턱을 온도로 바꿔 봄"""
    src = open(FW + "/ntc_conv.c", encoding="utf-8").read(); hd = open(FW + "/ntc_conv.h", encoding="utf-8").read()
    if re.search(r"conv\(ratio,[^)]*\d\.\d", src): die("ntc_conv.c 에 손으로 쓴 저항 값이 있음")
    mac = dict(re.findall(r"#define (NTC_\w+_RATIO)\s+([\d.]+)f", hd))
    out = []
    for n, fn, lo, hi in (("AIR", "ntc_c", -40, 125), ("DIS", "ntc_dis_c", -30, 130), ("SHELL", "ntc_shell_c", -40, 150), ("IPM", "ntc_ipm_c", -30, 150), ("OUT", "ntc_out_c", -40, 125), ("WIND", "ntc_wind_c", -40, 200)):
        m = re.search(fn + r"\(float ratio\) \{.*?ratio > (\w[\w.]*) && ratio < (\w[\w.]*)\)", src, re.S)
        if not m: die(fn + " 의 단선·단락 한계를 못 읽음")
        s, o = (float(mac.get(x, x.rstrip("f"))) for x in m.groups()); to, ts = temp(d, n, o), temp(d, n, s)
        out.append(f"{n} {to:.0f}~{ts:.0f}")
        if to > lo or ts < hi: die(f"{n}: 읽히는 범위 {to:.0f}~{ts:.0f} °C 가 필요한 {lo}~{hi} °C 를 못 덮음")
    t, m_, b = (d["DIV_SHELL_" + x][0] for x in "TMB"); S = t + m_ + b; hot, cold = temp(d, "SHELL", b / S), temp(d, "SHELL", (m_ + b) / S)
    if abs(hot - 115) > .5: die(f"몸통 비교기 문턱 {hot:.1f} °C (115 ±0.5 여야 함)")
    if not -12 < cold < 0: die(f"몸통 비교기 끊김 문턱 {cold:.1f} °C (−12~0 여야 함)")
    t, m_, b = (d["DIV_WIND_" + x][0] for x in "TMB"); S = t + m_ + b; wh, wc = temp(d, "WIND", b / S), temp(d, "WIND", (m_ + b) / S)
    if abs(wh - 140) > 1: die(f"권선 비교기 문턱 {wh:.1f} °C (140 ±1 여야 함)")
    if not -15 < wc < -5: die(f"권선 비교기 끊김 문턱 {wc:.1f} °C (−15~−5 여야 함)")
    # E54: 바꿔 꽂히면 -10~60 °C 어디서나 30 K 넘게 다르게 읽혀야 함 (QA 12-27)
    res = lambda n, T: d["NTC_" + n][0] * math.exp(d["NTC_" + n][1] * (1 / (T + 273.15) - 1 / 298.15)); W = ("AIR", "OUT", "WIND"); gap = 1e9
    for T in range(-10, 61, 5):
        for s in W:
            for k in W:
                if s != k: gap = min(gap, abs(1 / (1 / 298.15 + math.log(res(k, T) / d["NTC_" + s][0]) / d["NTC_" + s][1]) - 273.15 - T))
    if gap < 30: die(f"바꿔 꽂힌 센서의 차이가 {gap:.0f} K (30 K 이상이어야 함)")
    out.append(f"권선 비교기 {wh:.1f} / {wc:.1f} °C, 바꿔 꽂힘 최소 {gap:.0f} K"); return f"읽히는 온도 {', '.join(out)} °C, 몸통 비교기 {hot:.1f} / {cold:.1f} °C"
if __name__ == "__main__":
    d = read(BOM); h = header(d); p = FW + "/sensor_const.h"
    if "--check" in sys.argv:
        if os.path.exists(LIVE) and read(LIVE) != d: die("ext 의 부품표 사본이 전장 부품표와 다름. sync_ext.sh 를 돌리고 다시 만들 것")
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != h: die("sensor_const.h 가 부품표와 다름. gen_sensor.py 를 돌릴 것")
    else: open(p, "w", encoding="utf-8").write(h)
    print("센서 상수 일치.", physics(d))
