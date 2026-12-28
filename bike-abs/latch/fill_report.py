"""report/index.html 의 {{...}} 자리를 시뮬레이션 결과로 채우고 그림을 report/img 로 복사. 결과는 report/out/index.html."""
import json, os, shutil, html
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, "report"); O = os.path.join(R, "out"); IMG = os.path.join(O, "img")
os.makedirs(IMG, exist_ok=True)
for f in ["latch_release.mp4", "latch_latched.png", "latch_released.png", "latch_3d_iso.png", "trigger_force.png", "release_angles.png",
          "stack_e2_contrib.png", "stack_e2_hist.png", "sim3d_distance.png", "sim3d_trace.png"]:
    shutil.copy(os.path.join(H, f), IMG)
F = os.path.join(H, "fea")
def fea(name):
    rs = []
    for h in sorted([p for p in os.listdir(F) if p.startswith(name + "_h") and p.endswith(".json")], key=lambda p: -float(p[len(name) + 2:-5])):
        try:
            rs.append((float(h[len(name) + 2:-5]), json.load(open(os.path.join(F, h)))["static"]))
        except Exception:
            pass
    return rs
rows, imgs, s2 = [], [], None
spec = [("sear2", "2단 레버", "롤러 축에 800 N (+X), 피벗과 꼬리 고정", "합금강 4140 담금질 (항복 약 650 MPa)", 650),
        ("anchor", "앵커 + 톱니", "톱니 면에 800 N (-X), 배럴 자리 고정", "침탄 경화강 심부 (항복 약 600 MPa)", 600),
        ("sear1", "1단 레버", "롤러 축에 38 N (-X), 피벗 고정", "합금강 (항복 약 650 MPa)", 650)]
for key, nm, load, mat, sy in spec:
    rs = fea(key)
    if not rs:
        continue
    hh, s = rs[-1]
    p99 = s["p99_von_mises_MPa"]
    conv = f" (요소 {rs[0][0]} mm: {rs[0][1]['p99_von_mises_MPa']:.0f})" if len(rs) > 1 else ""
    if key == "sear2":
        s2 = p99
    rows.append(f'<tr><td data-l="부품">{nm}</td><td data-l="하중">{load}</td><td class="n" data-l="응력">{p99:.0f} MPa{conv}</td>'
                f'<td class="n" data-l="처짐">{s["max_disp_mm"]*1000:.1f} µm</td><td data-l="재료">{mat}</td><td class="n ok" data-l="안전율">{sy/p99:.1f}</td></tr>')
    src = os.path.join(F, f"{key}_h{hh}_vm.png")
    if os.path.exists(src):
        shutil.copy(src, os.path.join(IMG, f"fea_{key}.png"))
        imgs.append(f'<div class="card"><img src="img/fea_{key}.png" alt="{nm} 응력 분포"><p class="cap">{nm} 응력 분포 ({load})</p></div>')
D = json.load(open(os.path.join(H, "..", "sim3d", "latch_v2_check.json")))
SN = {"dry": "마른", "wet": "젖은", "gravel": "자갈", "ice": "빙판"}
sim = []
for c in D["cases"]:
    lab = f"{SN[c['surface']]}, 뒤 {c['Trear']}" + (f" + 앞 {c['Tfront']}" if c["Tfront"] else "")
    sim.append(f'<tr><td data-l="노면">{lab}</td><td class="n" data-l="장치 없음">{c["none"]["lock"]:.2f} s</td><td class="n" data-l="이전 래치">{c["v1 이전"]["lock"]:.2f} s</td>'
               f'<td class="n" data-l="새 래치">{c["v2 새 래치"]["lock"]:.2f} s</td><td class="n" data-l="풀린 횟수">{c["v2 새 래치"]["trips"]}</td></tr>')
t = open(os.path.join(R, "index.html")).read()
t = t.replace("{{S2_P99}}", f"{s2:.0f}").replace("{{FEA_ROWS}}", "".join(rows)).replace("{{FEA_IMGS}}", "".join(imgs)).replace("{{SIM_ROWS}}", "".join(sim))
assert "{{" not in t
open(os.path.join(O, "index.html"), "w").write(t)
print("ok", s2, len(rows))
