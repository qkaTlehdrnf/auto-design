"""서비스 부서 5) 개선안 확인: (a) 보조 팬만 떼기, (b) 송풍 모터+임펠러를 뒤로 뽑는 카트리지, (c) 뒤로 빠지는 틈. python3 plan3d_b.py <snap> <out>"""
import sys, json, numpy as np, trimesh, manifold3d as mf
from multiprocessing import Pool
import groups
G = groups.G
G["보조팬"] = ["aux_fan_120"]; G["HP모듈"] += ["aux_fan_shroud"]
G["송풍기"] = ["fan_housing_rear", "fan_housing_front", "fan_inlet_gasket"]; G["송풍카트리지"] = ["fan_impeller_FC170x80", "fan_motor_extrotor"]
import sweep as W, plan3d as P3
MOD = "--mod" in sys.argv
if MOD:   # 하우징 뒷벽에 Ø176 구멍 (모터 판이 덮음). 앞 0~32 mm 볼류트는 그대로
    c = mf.Manifold.cylinder(90, 88, 88, 96).rotate((-90, 0, 0)).translate((225, 560, 148))
    m = (W.MM["fan_housing_rear"] - c); W.MM["fan_housing_rear"] = m; M = m.to_mesh()
    t = trimesh.Trimesh(np.asarray(M.vert_properties)[:, :3], np.asarray(M.tri_verts)); W.MS["fan_housing_rear"] = t; W.BV["fan_housing_rear"] = W.bvh(t); W.BB["fan_housing_rear"] = t.bounds
C = [("보조팬", ["뒤판"]), ("보조팬", ["오른옆판"]), ("보조팬", ["오른옆판", "드럼모터"]), ("송풍카트리지", ["뒤판"]), ("송풍카트리지", ["뒤판", "뒤덕트"])]
if __name__ == "__main__":
    with Pool(4) as po: R = po.map(P3.solve, C, chunksize=1)
    json.dump(R, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    for r in R: print("mod" if MOD else "now", r[0], "|", ",".join(r[1]), "|", r[2], r[3], r[4][-3:] if r[4] else r[5])
