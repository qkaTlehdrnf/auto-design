# 12-28 서비스 요청: 빈 드럼 점검 (45 Hz) 에서 증발기 한 회로 막힘의 두 회로 출구 관 온도. hx2 는 회로별 출구를 돌려주는 /tmp/hxc 복사본 사용 (설계 원본 안 고침)
import sys, os, json
sys.path.insert(0, "/tmp/hxc"); HP10 = "/mnt/project-files/dryer24/hp10"; sys.path.insert(1, HP10); os.chdir(HP10)
import hx2, sim2
from hx2 import T_of
K0 = 273.15
orig = sim2.solve_coil
def case(name, Tamb, Ta_e, w_e, charge_f=1.0, cf=None):
    last = {}
    def sc(c, mode, *a, **k):
        if c is sim2.EV and cf is not None: k["circ_frac"] = cf
        r = orig(c, mode, *a, **k)
        if c is sim2.EV: last["ev"] = r
        return r
    sim2.solve_coil = sc
    try:
        cyc = sim2.Cycle2(sim2.DESIGN["charge_g"] * charge_f, sim2.DESIGN["cap_D"], sim2.DESIGN["cap_L"]); cyc.comp.n = 45.0
        for _ in range(6): s = cyc.solve((Ta_e, w_e, 0.09, Tamb, False, 1.0, 1.0, 230.0))
        outs = last["ev"]["circ_out"]
        Tcirc = [round(T_of(P, h) - K0, 1) for P, h in outs]
        return dict(name=name, room=Tamb, evap_air_in=Ta_e, Te=round(float(s["Te"]), 1), SH=round(float(s["SH"]), 1), Tc=round(float(s["Tc"]), 1),
                    Tdis=round(float(s["T2"]), 1), circ_out_T=Tcirc, circ_diff=round(abs(Tcirc[0] - Tcirc[-1]), 1),
                    diag=round(float(s["SH"]) + float(s["T2"]) - float(s["Tc"]), 1))
    except Exception as e:
        return dict(name=name, error=repr(e)[:300])
    finally:
        sim2.solve_coil = orig
out = []
for Tamb, Ta_e, w in ((23.0, 33.0, 0.010), (35.0, 45.0, 0.016)):
    for g in (1.0, 114 / 140):
        lab = "140g" if g == 1.0 else "114g"
        out.append(case(f"정상 {lab} 방{Tamb:g}", Tamb, Ta_e, w, g))
        out.append(case(f"한 회로 막힘 5 % {lab} 방{Tamb:g}", Tamb, Ta_e, w, g, cf=[1.0, 0.05]))
        out.append(case(f"한 회로 반 막힘 50 % {lab} 방{Tamb:g}", Tamb, Ta_e, w, g, cf=[1.0, 0.5]))
json.dump(out, open("/mnt/project-files/dryer24/perf/service_diag/diag_empty.json", "w"), indent=1, ensure_ascii=False)
for o in out: print(o)
