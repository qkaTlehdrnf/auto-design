# 12-25 QA·성능: 팬 회전수 기준의 운전 사이 동작 (떠다니는 기준, 청소 감지, 스펀지 막힘). 3.5 kg 면으로 짧게.
import ctypes as C, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hil_hp as H
class HpLog(C.Structure):
    _fields_ = [(n, C.c_uint32) for n in ("soft_hp_trips", "hp_switch_trips", "ipm_derate", "ipm_trips", "fire_trips")] + [("fire_lock", C.c_uint8)] + \
               [(n, C.c_float) for n in ("fan_rpm_ref", "fan_rpm_last", "ref_drift_pct", "fan_rpm_first", "first_sum")] + [("runs_since_clean", C.c_uint16), ("first_n", C.c_uint16), ("hi_start_runs", C.c_uint8), ("runs_since_filter_out", C.c_uint8), ("reed_seen_out", C.c_uint8), ("reed_fault", C.c_uint8), ("comp_hot", C.c_uint8), ("door_mis_n", C.c_uint8), ("hps_lock", C.c_uint8), ("hps_aux", C.c_uint8)] + [(n, C.c_float) for n in ("hps_tc", "hps_hz", "amb_start", "amb_max")] + [("hot5_n", C.c_uint16), ("hot6_n", C.c_uint16), ("timeout_n", C.c_uint16), ("soft_end_n", C.c_uint16)]
L = HpLog.in_dll(H.lib, "hp_log")
def seq(name, plan):
    for f in ("fan_rpm_ref", "fan_rpm_last", "ref_drift_pct", "fan_rpm_first", "first_sum"): setattr(L, f, 0.0)
    L.runs_since_clean = 0; L.first_n = 0; L.hi_start_runs = 0
    rows = []
    for k, (lint, rk) in enumerate(plan):
        r = H.run(f"{name} {k+1}", load=3.5, lint=lint, rpm_k=rk, dt=6.0)
        rows.append(dict(run=k + 1, lint=lint, rpm_k=rk, warn_filter=r["warn_filter"], warn_min=r["warn_filter_min"], warn_sponge=r["warn_sponge"],
                         ref=round(L.fan_rpm_ref), first=round(L.fan_rpm_first), drift=L.ref_drift_pct, since_clean=L.runs_since_clean, hi_start=L.hi_start_runs)); print(name, rows[-1], flush=True)
    return rows
if __name__ == "__main__":
    out = {}
    out["A 청소 안 함, 회당 +2 % 린트 (회전수 +0.5 %/회)"] = seq("A", [(min(0.9, 0.025 * k), 1.0) for k in range(22)])
    out["B 매회 청소, 스펀지 서서히 막힘 (회당 +1 %)"] = seq("B", [(0.0, 1.0 + 0.012 * k) for k in range(20)])
    out["C 막힘 뒤 청소 (회전수 뚝)"] = seq("C", [(0.0, 1.0)] * 3 + [(0.3, 1.0), (0.6, 1.0), (0.0, 1.0), (0.0, 1.0)])
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hil_rpm_seq.json"), "w"), indent=1, ensure_ascii=False)
    for k, rows in out.items():
        print(k)
        for r in rows: print("  ", r)
