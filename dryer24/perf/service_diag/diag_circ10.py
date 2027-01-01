# 12-28 서비스 진단 온도: 설계 hp10/sim2.py (증발기 Ø5 2회로) 사이클 한 점, 45 Hz, 드럼 출구 공기 40 C 45 g/kg, 0.09 kg/s, 방 23 C
import sys, os, json
HP10 = "/mnt/project-files/dryer24/hp10"; sys.path.insert(0, HP10); os.chdir(HP10)
import sim2, hx2
orig = sim2.solve_coil if hasattr(sim2, "solve_coil") else hx2.solve_coil
def case(name, charge_f=1.0, capD_f=1.0, cf=None):
    def sc(c, mode, *a, **k):
        if c is sim2.EV and cf is not None: k["circ_frac"] = cf
        return orig(c, mode, *a, **k)
    sim2.solve_coil = sc
    try:
        cyc = sim2.Cycle2(sim2.DESIGN["charge_g"] * charge_f, sim2.DESIGN["cap_D"] * capD_f, sim2.DESIGN["cap_L"])
        cyc.comp.n = 45.0
        s = None
        for _ in range(6):
            s = cyc.solve((40.0 + 273.15 if False else 40.0, 0.045, 0.09, 23.0, False, 1.0, 1.0, 230.0))
        ev = s["evap"]; co = s["cond"]
        return dict(name=name, Te=round(s["Te"], 1), Tc=round(s["Tc"], 1), SH=round(s["SH"], 1), SC=round(s["SC"], 1),
                    T_suct=round(s["Te"] + s["SH"], 1), T_liq=round(s["T3_liq"], 1), Tdis=round(s["T2"], 1), Wel=round(s["Wel"]),
                    Qe=round(s["Qe"]), evap_air_out=round(ev["Ta_out"], 1), cond_air_out=round(co["Ta_out"], 1),
                    dis_minus_Tc=round(s["T2"] - s["Tc"], 1), evap_approach=round(40.0 - s["Te"], 1), m_g_s=round(s["m"] * 1e3, 2))
    except Exception as e:
        return dict(name=name, error=repr(e)[:300])
    finally:
        sim2.solve_coil = orig
out = [case("정상 140 g"), case("한 회로 유량 −10 %", cf=[1.0, 0.9]), case("한 회로 유량 −25 %", cf=[1.0, 0.75]), case("114 g 정상", charge_f=114/140), case("114 g 한 회로 −10 %", charge_f=114/140, cf=[1.0, 0.9])]
json.dump(out, open("/mnt/project-files/dryer24/perf/service_diag/diag_circ10.json", "w"), indent=1, ensure_ascii=False)
for o in out: print(o)
