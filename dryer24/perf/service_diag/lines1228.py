# 12-28 밤: 설계 CAD 관 길이 (CAD+10 %) 로 sim2 LINES 를 고쳤을 때 한 점 (45 Hz, 드럼 출구 40 C 45 g/kg, 0.09 kg/s, 방 23 C)
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diag
sim2 = diag.sim2
OLD = dict(sim2.LINES)
NEW = dict(OLD, discharge=(OLD["discharge"][0] * 0.90, OLD["discharge"][1]), cond_to_aux=(OLD["cond_to_aux"][0] * 0.80, OLD["cond_to_aux"][1]),
           aux_to_drier=(OLD["aux_to_drier"][0] * 0.36, OLD["aux_to_drier"][1]), suction=(OLD["suction"][0] * 0.32, OLD["suction"][1]))
out = []
for g in (140, 114):
    for nm, L, su in (("옛 길이", OLD, 6.0), ("CAD 길이", NEW, 6.0), ("CAD 길이 + 흡입 열 받음 비례 1.9 W/K", NEW, 1.9)):
        sim2.LINES.clear(); sim2.LINES.update(L)
        orig_init = sim2.Cycle2.__init__
        def init(self, *a, _su=su, **k):
            orig_init(self, *a, **k); self.suc_UA = _su; self.dis_UA = 0.5
        sim2.Cycle2.__init__ = init
        r = diag.case(f"{g} g {nm}", charge_f=g / 140)
        sim2.Cycle2.__init__ = orig_init
        out.append(r); print(r, flush=True)
sim2.LINES.clear(); sim2.LINES.update(OLD)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lines1228.json"), "w"), indent=1, ensure_ascii=False, default=float)
