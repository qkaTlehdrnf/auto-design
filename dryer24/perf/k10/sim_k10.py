"""QA round 2: re-run option A (8 cc, evap 3 rows) with the CAD coil geometry of 2026-12-20 16:45 + capillary SH/SC, and a leak sweep for the felt/gasket pass criterion.
(base text from sim_p1c) High-resolution drying runs for the performance dept: leak model check + P1/P2 package (two-phase eco).
Leak model 'exfil' (corrected): a fraction f_leak of the humid drum-outlet air leaves the loop and is replaced by room air
at the coil inlet; the drum receives the coil-outlet air. The original model mixed room air in at the drum inlet, i.e. it
exhausted dry post-evaporator air, which under-counts vapour lost through leaks (condensation efficiency too high).
Two phases: A until the dry-basis moisture X drops below XSW, then B (inverter low speed + low airflow).
Usage: python3 sim_p12.py <hpdir> <outdir> <nproc>
"""
import sys, os, json, time
os.environ["OMP_NUM_THREADS"] = "1"
HP, OUT, NP = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.path.insert(0, HP); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from multiprocessing import Pool
import sim_detail as SD
SD.TG = np.arange(16.0, 74.1, 2.0)   # hot-room runs reach T1 > 62
from scipy.interpolate import RegularGridInterpolator
from hpmodel import w_sat
BE, BC = 0.077, 0.074            # rev9 CFD exit-plane bypass
def build(tag, ma, rpm, ua=0.0, vd=9.5, rows=3, geo="old", sh=5.0, sc=4.0, tamb=22.0, etam=0.88):
    f = os.path.join(OUT, f"table_{tag}.json")
    if not os.path.exists(f):
        os.environ.update(BE=str(BE), BC=str(BC), MA=str(ma), RPM=str(rpm), UA_NAT=str(ua), VD=str(vd), EVAP_ROWS=str(rows), HXGEO=geo, SH=str(sh), SC=str(sc), TAMB=str(tamb), ETA_M=str(etam))
        t0 = time.time()
        with Pool(NP) as p: rows = p.map(SD.row, [(float(T), a) for a in (0, 1) for T in SD.TG], chunksize=1)
        res = [x for r_ in rows for x in r_]; json.dump(res, open(f, "w"))
        print(tag, "table", round(time.time() - t0), "s, failed", sum(not r[4] for r in res), flush=True)
    res = json.load(open(f)); TG, RG, KEYS = SD.TG, SD.RG, SD.KEYS
    A = {a: {k: np.full((len(TG), len(RG)), np.nan) for k in KEYS} for a in (0, 1)}
    for T1, rh, a, d, ok in res:
        i = int(round((T1 - TG[0]) / 2)); j = int(np.argmin(abs(RG - rh)))
        for k in KEYS: A[a][k][i, j] = d[k] if ok else np.nan
    for a in A:
        for k in KEYS:
            M = A[a][k]
            for i in range(M.shape[0]):
                ok = ~np.isnan(M[i])
                if ok.sum() >= 2: M[i] = np.interp(RG, RG[ok], M[i][ok])
            for j in range(M.shape[1]):
                ok = ~np.isnan(M[:, j])
                if ok.sum() >= 2: M[:, j] = np.interp(TG, TG[ok], M[:, j][ok])
    I = {a: {k: RegularGridInterpolator((TG, RG), A[a][k], bounds_error=False, fill_value=None) for k in KEYS} for a in A}
    def table(T1, w1, aux):
        rh = min(max(w1 / w_sat(T1), RG[0]), 1.0); T = min(max(T1, TG[0]), TG[-1])
        d = {k: float(I[int(aux)][k]((T, rh))) for k in KEYS}; d["mcond"] = max(d["mcond"], 0.0); return d
    return table

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    VD = 7.0; EM = 0.93                       # inverter BLDC rotary ~7 cc, motor eff. +5 pp vs 0.88
    SPEEDS = (35, 45, 55, 66, 72)             # rps (Hz); 57-64 forbidden (rear 60-61 Hz mode)
    TABS = {}
    SHv, SCv, TAG = float(os.environ.get("SHV", "9.8")), float(os.environ.get("SCV", "4.5")), os.environ.get("TTAG", "")
    for tamb in tuple(float(x) for x in os.environ.get("TAMBS", "23,43").split(",")):
        for f_ in SPEEDS:
            TABS[(tamb, f_)] = build(f"inv7{TAG}_t{int(tamb)}_{f_}", 0.090, f_ * 60, 3.6, VD, 3, "cad", SHv, SCv, tamb, EM)
    src = open(os.path.join(HP, "sim_hp.py"), encoding="utf-8").read().split('if __name__ == "__main__":')[0]
    rep = [('        P_motor = 245.0', '        P_motor = PMOT'),
           ('s = balance(cyc, T1, w1, ma_eff, aux and aux_ok, guess=guess, BF=BF)',
            'T1c, w1c = ((1 - f_leak) * T1 + f_leak * T_amb, (1 - f_leak) * w1 + f_leak * w_amb); s = CTRL.table(T1c, w1c, aux and aux_ok, t)'),
           ('guess = (s["Te"], s["Tc"])', 'pass'),
           ('T3 += 60.0 / (ma_eff * cp_a)', 'T3 += FANH / (ma_eff * cp_a)'),
           ('        Tin = (1 - f_leak) * T3 + f_leak * T_amb', '        Tin = T3'),
           ('        win = (1 - f_leak) * w2 + f_leak * w_amb', '        win = w2'),
           ('            if s["Tc"] >= 66: aux = True', '            CTRL.update(s["Tc"], t)\n            if s["Tc"] >= 64 and CTRL.at_min(): aux = True'),
           ('            elif s["Tc"] <= 62: aux = False', '            elif s["Tc"] <= 61: aux = False'),
           ('trip = s and (s["Tdis"] >= 105 or s["Pc"] >= 26 or Ta >= 70)', 'trip = s and (s["Tdis"] >= 105 or s["Tc"] >= 67 or Ta >= 70)'),
           ('if comp and trip and comp_t >= 180: comp, comp_t = False, 0', 'if comp and trip: comp, comp_t = False, 0'),
           ('            if dry_cnt >= 60 or t >= tmax: phase, t_cool = "cool", t',
            '            if dry_cnt >= 60 and CONF["t_sense"] is None: CONF["t_sense"] = t\n            if (CONF["t_sense"] is not None and t - CONF["t_sense"] >= CONF["extra"](CONF["t_sense"])) or t >= tmax: phase, t_cool = "cool", t')]
    for a, b in rep:
        assert a in src, a; src = src.replace(a, b)
    class Ctrl:
        """speed-first condensing control: Tc > 64 C -> step down one speed (hold 60 s), Tc < 61 -> step back up to the course speed"""
        def __init__(self, tamb, course):
            self.tamb = tamb; self.ladder = [f_ for f_ in SPEEDS if f_ <= course]; self.i = len(self.ladder) - 1; self.tlast = -1e9; self.hist = []
        def table(self, T1, w1, aux, t):
            d = TABS[(self.tamb, self.ladder[self.i])](T1, w1, aux); self.hist.append(self.ladder[self.i]); return d
        def update(self, Tc, t):
            if t - self.tlast < 60: return
            if Tc > 64 and self.i > 0: self.i -= 1; self.tlast = t
            elif Tc < 61 and self.i < len(self.ladder) - 1: self.i += 1; self.tlast = t
        def at_min(self): return self.i == 0
    CONFIRM = os.environ.get("CONFIRM") == "1"
    def runner(tamb, course):
        c = Ctrl(tamb, course); g = {"__name__": "simi", "CTRL": c, "PMOT": 155.5, "FANH": 42.0, "CONF": dict(t_sense=None, extra=(lambda ts: 0.0) if not CONFIRM else (lambda ts: 60 * min(5.0, max(2.0, 2.0 + 3.0 * (ts / 60 - 60) / 60))))}
        exec(compile(src, "simi", "exec"), g); return g["run"], c
    cases = [("eco 55 Hz 7 kg 23C", 23.0, 55, dict(load=7.0, T_amb=23.0, RH_amb=0.55)),
             ("eco 55 Hz 3.5 kg 23C", 23.0, 55, dict(load=3.5, T_amb=23.0, RH_amb=0.55)),
             ("fast 66 Hz 7 kg 23C", 23.0, 66, dict(load=7.0, T_amb=23.0, RH_amb=0.55)),
             ("fast 72 Hz 7 kg 23C", 23.0, 72, dict(load=7.0, T_amb=23.0, RH_amb=0.55)),
             ("eco 55 Hz 7 kg 43C", 43.0, 55, dict(load=7.0, T_amb=43.0, RH_amb=0.40)),
             ("fast 66 Hz 7 kg 43C", 43.0, 66, dict(load=7.0, T_amb=43.0, RH_amb=0.40))]
    sel_ = os.environ.get("CASES")
    if sel_ == "k10": cases = [("10kg c45", 23.0, 45, dict(load=10.0, T_amb=23.0, RH_amb=0.55)), ("10kg c55", 23.0, 55, dict(load=10.0, T_amb=23.0, RH_amb=0.55)), ("10kg c72", 23.0, 72, dict(load=10.0, T_amb=23.0, RH_amb=0.55)), ("5kg c55", 23.0, 55, dict(load=5.0, T_amb=23.0, RH_amb=0.55))]; sel_ = None
    if sel_ == "d2": cases = [("D2 3 lb", 23.0, 55, dict(load=1.361*1.07, X0=(0.575-0.07)/1.07, Xend=(0.02-0.07)/1.07, T_amb=23.9, RH_amb=0.50))]; sel_ = None
    if sel_ == "na": cases = [("NA 114 g 7 kg 23.9C eco 55 + confirm", 23.9, 55, dict(load=7.0, T_amb=23.9, RH_amb=0.50))]
    elif sel_: cases = [c for c in cases if c[0] in sel_.split("|")]
    out = {}
    for nm, tamb, course, kw in cases:
        run, c = runner(tamb, course)
        r, a = run(dt=1.0, name=nm, f_leak=0.03, Vd=VD, **kw)
        dry = a[:, 0] < r["time_min"] - 3.1; pel = a[dry, 7]
        r["comp_trips"] = int(np.sum((pel[1:] == 0) & (pel[:-1] > 0)))
        r["aux_fan_duty_pct"] = round(100 * float(np.mean(a[:, 10][a[:, 7] > 0])) if (a[:, 7] > 0).any() else 0.0, 1)
        hs = np.array(c.hist); r["speed_share_pct"] = {str(f_): round(100 * float(np.mean(hs == f_)), 1) for f_ in SPEEDS if (hs == f_).any()}
        r = {k_: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for k_, v in r.items()}
        out[nm] = r; print(nm, r["time_min"], r["energy_kWh"], r["condensation_eff_pct"], r["max_Tdis_C"], r["max_Tcond_C"], r["aux_fan_duty_pct"], r["comp_trips"], r["speed_share_pct"], flush=True)
    json.dump(out, open(os.path.join(OUT, os.environ.get("OUTJ", "sim_inv.json")), "w"), indent=1, ensure_ascii=False)
