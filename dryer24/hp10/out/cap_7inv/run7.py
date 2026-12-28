import sys, json
sys.path.insert(0, "/mnt/project-files/dryer24/hp2")
import sim2
D, L, load, loss = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
sim2.DESIGN.update(dict(Vd=7.0, inverter=True, cap_D=D * 1e-3, cap_L=L, charge_g=140))
import sim2 as S
S.Cycle2.__init__.__defaults__ = (7.0,) + S.Cycle2.__init__.__defaults__[1:]
r = S.run(f"cap{D}x{L}_{load}kg_loss{loss}", load=load, f_leak=0.03, inv_loss=bool(loss), ctrl_W=12.3 if loss else 0.0, drum_motor_W=75.0)
print(json.dumps(r, ensure_ascii=False))
json.dump(r, open(f"/mnt/project-files/dryer24/hp2/out/cap_7inv/run_{D}_{L}_{load}_{loss}.json", "w"), ensure_ascii=False)
