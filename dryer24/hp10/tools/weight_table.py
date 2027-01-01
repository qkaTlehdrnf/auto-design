"""10 kg CAD 무게 어림: out/parts.json 의 부피 x 재료 글로 고른 밀도 + 표준품 어림값. 실행: python3 tools/weight_table.py -> tools/weight_table.md"""
import json, re, os, collections
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(H, "out", "parts.json")))
D = [(r'예압 부재', None), (r'Cu|구리', 8.9), (r'인청동', 8.8), (r'SECC|SPCC|SGCC|SUS|STS|강판|스프링강|SK5|강 |강$|Steel|steel|S45C|SWRH|탄소강|SCM|철', 7.85),
     (r'AL6063|알루미늄|Al|A\d{4}|ADC', 2.7), (r'NdFeB|페라이트', 7.5), (r'FR4', 1.85), (r'유리', 2.5), (r'고무|EPDM|실리콘|TPE|NBR', 1.2),
     (r'폼|EPS|PE 발포|부직포|펠트|felt|스펀지|PU', 0.05), (r'PA66|PA6|POM|PBT', 1.4), (r'PC|ABS|PP|PE|PS|수지|플라스틱|PPS|PMMA', 1.1)]
FIX = {"rear_felt_foam": 0.05, "front_felt_foam": 0.05}   # 생산기술 12-31: 예압 부재는 얇은 STS 스프링 띠, CAD 는 꽉 찬 고리라 따로 어림
EST = dict(bearing_6204=0.11, overflow_probe=0.005, comp_shell_ntc=0.005, aux_fan_120=0.25, motor_earth_spring=0.002, filter_drier=0.06, hp_switch=0.06,
           service_port=0.02, ntc_discharge=0.005, ntc_cond_out=0.005, ntc_evap_in=0.005, ntc_suction=0.005, lint_hall_sensor=0.003, condensate_pump=0.35,
           siphon_vent=0.01, drain_port_P=0.03, drain_port_T=0.02, tank_full_hall=0.005, drum_hall_sensor=0.003, door_hall=0.005, door_switch=0.02,
           fire_buzzer=0.005, serial_port=0.005, ipm_fan=0.03, pcb_components=0.25, harness_ui=0.12, harness_drive=0.25, power_cord=0.45, ntc_air_out=0.005,
           ntc_fire=0.005, thermal_fuse=0.002, fire_sense_conn=0.005, ntc_air_in=0.005, ntc_amb=0.005, evap_drain_wick=0.002, glass_tape=0.002)
ADJ = [("rear_bulkhead 비드를 꽉 찬 살로 그림 (생산기술 12-31)", -0.4)]
mod = collections.defaultdict(float); rows = []; unk = []
for n, p in P.items():
    if n in FIX: kg = FIX[n]
    elif p.get("mass_kg") is not None: kg = p["mass_kg"]
    elif n in EST: kg = EST[n]
    else:
        mat = str(p.get("material", "")); v = p.get("volume_cm3") or 0; rho = None
        for pat, r in D:
            if r and re.search(pat, mat): rho = r; break
        if rho is None: unk.append((n, mat[:30], round(v))); continue
        kg = v * rho / 1000
    mod[p.get("module", "?")] += kg; rows.append((kg, n))
tot = sum(mod.values()) + sum(a for _, a in ADJ)
L = ["# 10 kg CAD 무게 표 (어림, tools/weight_table.py 로 만듦)", "", "CAD 부피 x 재료 글로 고른 밀도 + 표준품 어림 (카탈로그 기억값). 판정용 아님.", "", "| 모듈 | kg |", "|---|---|"]
L += [f"| {k} | {v:.2f} |" for k, v in sorted(mod.items(), key=lambda x: -x[1])]
L += [f"| 고침: {t} | {a:+.2f} |" for t, a in ADJ] + [f"| **합** | **{tot:.1f}** |", "", "무거운 부품 15:", ""]
L += [f"- {n}: {kg:.2f} kg" for kg, n in sorted(rows, reverse=True)[:15]]
L += ["", f"무게를 못 정한 부품 {len(unk)}개: " + ", ".join(f"{a} ({b}, {c} cm³)" for a, b, c in unk)]
L += ["", "## 12-27 감량안 (CAD 에 아직 없음)", "| 안 | kg | 상태 |", "|---|---|---|",
      "| 옆판 0.8 -> 0.7 + 비드 | -1.0 | 문 처짐 합격 (생산기술 12-31: 15 kg 0.00, 22.5 kg 0.06), QA 떨림·눌림 판정 대기 |",
      "| 뒤판 0.8 -> 0.6 | -0.76 | QA FEA 대기 |", "| 베어링 덧판 1.5 + 채널 1.2 | -0.67 | QA 판정 대기 (생산기술 12-31 추가) |",
      "| 뒤 칸막이 1.2 -> 1.0 + 리브 | -0.6 | QA 모달 대기 |", "| 앞 칸막이 1.2 -> 1.0 | -0.29 | QA FEA 대기 (생산기술 12-31 정정, 큰 구멍 때문) |",
      "| 바닥판 1.2 -> 1.0 | -0.68 | 미룸 |", "| 롤러 받침 2.0 -> 1.6 | 0 | 거둠 (1.6 이면 약 240 MPa, 항복 초과) |", "| 드럼 뒤판 얇게 | 0 | 버림 |"]
open(os.path.join(H, "tools", "weight_table.md"), "w").write("\n".join(L))
print(round(tot, 1), "kg, unknown", len(unk))
