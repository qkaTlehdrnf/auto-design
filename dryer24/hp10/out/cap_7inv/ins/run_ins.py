import sys, json
sys.path.insert(0, "/mnt/project-files/dryer24/hp2")
import sim2 as S
S.Cycle2.__init__.__defaults__ = (7.0,) + S.Cycle2.__init__.__defaults__[1:]
case, load = sys.argv[1], float(sys.argv[2])
ua = dict(base=(6.0, 3.0), duct=(6.0, 1.0), full=(4.0, 1.0), cad=(6.0, 1.7))[case]
r = S.run(f"{case}_{load}", load=load, f_leak=0.03, drum_motor_W=75.0, ctrl_W=8.8, fan_pf=64/115, UA_cab=ua[0], UA_duct=ua[1])
json.dump(r, open(f"/mnt/project-files/dryer24/hp2/out/cap_7inv/ins/{case}_{load}.json", "w"), ensure_ascii=False, indent=1, default=float)
