"""hp10 부품표로 원가 다시 계산 (구매, 2027-01-01). python3 recalc_hp10.py
입력: ../../hp10/out/parts.json·fasteners.json (뽑은 판은 출력에 파일 시각으로 적음), ../out/module_cost.json (extras 78줄, conditional_cuts).
방법: 옛 본 숫자 532.36 = [hp2 부품표 module_case 403.66 + extras 77.06] x 1.12 − 6.05 (압축기 사급).
 새 숫자 = [hp10 부품표 module_case + extras 가운데 CAD 에 아직 없는 몫] x 1.12 − 6.05.
 - 값 없는 새 표준품은 0.5 자리 채움 대신 PRICE 표 (재료·공정 어림).
 - extras 나 조건부 줄이 이미 값을 가진 CAD 부품은 0 (ZERO, 두 번 세지 않음).
 - CAD 가 값을 대신하는 extras 줄은 DROP/PART 로 빼거나 남는 몫만.
어림이며 견적 아님 (R2). 확신 낮은 줄은 LOW.
"""
import sys, os, json, csv, time, importlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
HP10 = os.path.join(H, '..', '..', 'hp10', 'out')
import cost_model10 as c

PRICE = {
    'ring_sleeve_': (0.03, '강 통 Ø8x5 아연'), 'aux_pclip': (0.06, 'P 클립 STS+EPDM'), 'ntc_evap_in_clip': (0.04, 'NTC 관 집게'), 'evap_in_stub': (0.10, 'Cu 짧은 관'),  # 11판 01-01 19:49
 'drum_motor_cradle': (1.0, 'SAPH440 급 3.0 판 전체 레이저·절곡 (drum_motor 부분 일치 17.0 막음)'),
 'hold_power_cord_rear_panel_': (0.03, '코드 클립 PA66 V-0'), 'hold_power_cord_ebox_': (0.03, '코드 클립'),
 'hold_door_switch_door_catch_': (0.0, '스냅 혀 (걸쇠 받침 한 몸)'), 'hold_fire_sense_conn_front_bulkhead_': (0.04, '커넥터 받침 스냅'),
 'hold_overflow_probe_hp_module_lower_': (0.0, '하우징 한 몸 보스'), 'hold_moisture_bars_lint_housing_': (0.0, '하우징 한 몸 보스'),
 'hold_cmp_terminal_cover_compressor_R290_': (0.0, '단자 울 스냅 걸이 (울 한 몸)'),
 'drier_clip_': (0.08, 'SUS 띠 + EPDM 고무 클립'),
 'motor_swing_spring_legs': (0.0, '같은 스프링 다리를 따로 그린 것 (생산기술 01-01 cutdown B)'),
 'ntc_cond_out_wire': (0.06, '응축 출구 NTC 선 (모듈 공급사)'), 'ntc_cond_out_tie': (0.02, '묶음 받침 + 끈'),
 'pal_weldnut_cap_': (0.0, '모세관 묶음 +0.65 줄 안'),
 'harness_drive_sleeve': (0.15, 'PA 주름관 V-0 잘라 씀'), 'harness_drive_pclip': (0.03, 'P 클립 PA66 V-0'),
 'defl_pulley': (1.10, '고정 뒤면 풀리 Ø50 PA66 대전 방지 + 6001ZZ (옛 idler_pulley 값)'),
 'motor_swing_washer': (0.02, 'POM 와셔 0.5'), 'motor_swing_stop_ring': (0.12, '강 고리 용접 + EPDM 겉 (공급사)'),
 'spine_edge_rubber': (0.04, 'EPDM U자 고무'), 'aux_duct_foam': (0.03, 'PE HF-1 폼 4장'),
 'cap_clip_bar': (0.04, 'PA66 V-0 막대'), 'capillary_foam': (0.0, '모세관 묶음 +0.65 줄 안'), 'capillary_clip_corner': (0.0, '모세관 묶음 줄 안'),
 'cap_hat_weldnut': (0.0, '모세관 묶음 줄 안'),
 'harness_drive_sleeve2': (0.15, 'PA 주름관 V-0 잘라 씀 (harness_drive 5.0 부분 일치 막음)'),
 'motor_swing_collar_': (0.04, '아연 도금 어깨 칼라 (모터 묶음 공급사)'),
 'motor_swing_spring': (0.45, 'Ø6.3 SWP-A 비틀림 스프링, 공급사 전수 힘 확인 포함'),
 'motor_swing_damper': (0.25, 'EPDM 마찰 패드 + 판 스프링'),
 'motor_swing_pin_rear': (0.12, 'Ø8 뒤 경첩 축 + E링'),
 'harness_sensor': (0.90, '24 V 저압 묶음 12선 약 1.4 m (전장 01-01 17:06: 5선 아님) 0.75 + 전기함 공급사로 옮긴 긴 선 셋 0.27 − 드럼 홀 배선 0.12 (extras 벨트 끊김 홀 줄)'),
  # 새 표준품·기타 어림 ($/개, 해외 공급사 단가 기준, 모델이 한국 배수를 곱하지 않는 구매품)
 'overflow_probe': (0.35, 'STS 두 핀 전극 + 수지 몸통 + 끝 저항'), 'idler_stop_pin': (0.02, '리벳 스터드'),
 'hose_pump_out': (0.35, '실리콘 Ø8/5 1.26 m'), 'siphon_vent': (0.25, '우산 고무 밸브'), 'siphon_return': (0.12, '실리콘 Ø6/4'),
 'drain_port_P': (0.6, '닫히는 꽂음 이음 + 체크 밸브 (LOW)'), 'drain_port_T': (0.08, ''), 'drain_loop_hose': (0.08, 'EPDM 짧은 고리'),
 'rb_grommet_T': (0.03, ''), 'hose_clip_': (0.02, 'PA66 호스 걸이'), 'hose_overflow_clip_': (0.02, ''),
 'label_rating': (0.0, '인쇄물 0.9 줄 안'), 'label_manual': (0.0, '인쇄물 0.9 줄 안'), 'label_w021_rear': (0.03, 'W021 뒤 안쪽 라벨'),
 'label_copy': (0.04, '사본 라벨 PET'), 'ebox_grommet_hv': (0.05, ''), 'ebox_grommet_lv': (0.05, ''), 'ebox_strain_clamp': (0.03, ''),
 'ebox_drip_lip': (0.03, 'SECC 작은 턱 (전기함 공급사)'), 'serial_port': (0.35, '매립 4핀 시리얼 단자 (LOW)'),
 'ipm_duct_foam': (0.02, ''), 'bulkhead_grommet_fs': (0.12, 'V-0 실리콘 막 찢음형'), 'evap_drain_wick': (0.05, '소결 다공질 블록 (LOW)'),
 'door_seal_soft': (0.2, '실리콘 스펀지 압출 + 테이프'), 'flap_magnet_': (0.03, ''), 'skin_tape': (0.15, '아크릴 폼 테이프 큰 면'),
 'glass_foam': (0.08, ''), 'glass_pads': (0.02, ''), 'glass_tape': (0.03, ''), 'hinge_bush_': (0.05, '소결 턱 부시'),
 'top_corner_foam_': (0.02, ''), 'top_hook_felt': (0.005, ''), 'top_lock_clipnut': (0.03, ''),
 'ts_R_gasket': (0.25, 'EPDM 스펀지 U 압출 + 다이컷 (LOW)'), 'motor_earth_bracket': (0.08, '인청동 프레스'),
 'lint_bridge_spring': (0.1, '17-7PH 손가락 띠'), 'lint_felt_bridge': (0.08, '아라미드 펠트 조각'),
 'hinge_fixed': (1.7, '550 MPa 형강 절단·가공·도금 (소재는 단면 폭 x 버림, LOW)'), 'hinge_tap_1': (0.35, 'SPCC 3.0 순차 + M5 탭'), 'hinge_tap_2': (0.12, ''),
 'door_lens': (4.5, '평면 강화유리 3.2 Ø452 + QA 조건 (옛 돔 6.5 − 2.5 + 0.5)'),
 'fan_motor_inner': (14.0, '내전형 BLDC 120 W (hp2 외전형 14.0 과 같은 값, LOW)'), 'harness_drive_clip_': (0.03, 'PA66 묶음 클립'),
 'comp_ntc_band': (0.0, 'extras 56·58 줄'), 'comp_ntc_clip': (0.0, 'extras 56·58'), 'comp_ntc_cap': (0.0, 'extras 56·58'), 'comp_shell_ntc': (0.0, 'extras 56'),
}
ZERO = {  # 값이 extras 나 조건부 줄에 있는 CAD 부품 → 0 (줄 이름)
 'rear_felt_foam': 'extras 13 펠트 예압', 'front_felt_foam': 'extras 13', 'lint_hall_sensor': 'extras 14·66', 'lint_filter_magnet': 'extras 14',
 'tank_full_hall': 'extras 76', 'door_hall': 'extras 29', 'fire_buzzer': 'extras 29 (+0.05 조건부)', 'bus_test_points': 'extras 29',
 'drum_hall_sensor': 'extras 38', 'drum_hall_magnet_1': 'extras 38', 'drum_hall_magnet_2': 'extras 38', 'drum_hall_conn': 'extras 38',
 'drum_hall_mag_holder_1': 'extras 38', 'drum_hall_mag_holder_2': 'extras 38', 'thermal_fuse': 'extras 68', 'fire_sense_conn': 'extras 70',
 'door_magnet': 'extras 47', 'motor_earth_spring': 'extras 67', 'e50_spring': 'extras 64', 'e50_hall_cup': 'extras 64', 'e50_plunger': 'extras 64', 'e50_guide': 'extras 64',
 'e50_speaker': '조건부 E50 1.58', 'e50_spk_tub': '조건부 E50', 'e50_spk_lid': '조건부 E50', 'e50_spk_gasket': '조건부 E50', 'e50_spk_bushing': '조건부 E50',
 'lp_switch': '조건부 저압 2.87', 'hp_switch_clip': '조건부 고압 0.26', 'filter2_strike_1': '조건부 0.06', 'filter2_strike_2': '조건부 0.06',
 'filter2_lip_front': '조건부 0.21', 'filter2_lip_rear': '조건부 0.21', 'evap_guard': '조건부 살창 0.73', 'harness_hv_sleeve': '조건부 0.09',
 'plug_lock_screw_top': '조건부 경첩 핀 0.27', 'plug_lock_screw_bot': '조건부 경첩 핀 0.27',
 'drain_port_P': '조건부 14:17 묶음 3.4·15:38 0.98', 'drain_port_T': '조건부 14:17', 'drain_loop_hose': '조건부 14:17', 'siphon_vent': '조건부 15:38', 'siphon_return': '조건부 15:38',
 'bulkhead_grommet_fs': '조건부 퓨즈·화재 선 0.33', 'glass_foam': '조건부 유리 붙잡기 1.2', 'glass_pads': '조건부 유리 붙잡기', 'glass_tape': '조건부 유리 붙잡기',
 'label_copy': '조건부 정격 라벨 둘 0.2', 'hinge_tap_1': '조건부 문 지지 1.38', 'hinge_tap_2': '조건부 문 지지 1.38', 'top_lock_bracket': '조건부 문 지지 (윗판 클립)', 'top_slide_hook': '조건부 문 지지',
 'top_lock_clipnut': '조건부 문 지지', 'gap_check_cover': '조건부 문 지지 (옆판 덧판)', 'fill_channel_cover': '조건부 급수 홈 덮개 0.1',
 'ebox_grommet_hv': 'extras 52 고무 테 3곳', 'ebox_grommet_lv': 'extras 52', 'harness_drive_clip_1': 'extras 49 하네스 클립', 'harness_drive_clip_2': 'extras 49',
 'ntc_fire': 'COTS ntc_fire 0.65 (이름이 ntc_ 로 0.32 잡힘 막음)',
}
for n in list(ZERO):
    pass
NUTS = ('hose_overflow_clip_', 'base_weldnut_', 'pal_weldnut_', 'rbr_gus_weldnut_', 'gap_cover_weldnut', 'evg_nut_')   # 조건부 너트·탭 1.3 과 살창 줄에 있음
# extras 줄: DROP (CAD 가 대신) 또는 남길 몫 (PART)
DROP = {10: 0.84, 15: 0, 19: 0, 20: 0, 31: 0, 39: 3.8, 45: 0.19, 48: 0, 57: 0, 62: 0, 63: 0, 71: 0, 73: 0.2}
WHY = {10: 'D1 문·노브·버튼·배수 호스는 CAD 값, 드럼 LED 0.71·패널 0.13 만 남김', 15: 'D2 바깥 부품이 CAD 에 다 있음', 19: 'D2 다듬기 CAD',
       20: '문 좌우 교체 부품 (탭 판 둘, 빈 덮개, 마개) CAD', 31: '손끼임 막이 CAD', 39: '10 kg 증분 손 계산 (d2_10kg_hand.md): 드럼·판·모듈 커짐은 CAD 로 셈, 모델 밖 몫 = 펠트 +0.25, 포장 +0.05, 버스 콘덴서 470 µF +0.5, 드럼 모터 120 W 로 바뀌면 +3.0 (성능 10 kg 사양; CAD 는 아직 75 W) → 3.8 (모터 그대로면 0.8)', 45: '경첩 손끼임 CAD, 투명 라벨·인쇄 0.19 만',
       48: '새 경첩 CAD', 57: '경첩 v12 핀·부시·마개 CAD', 62: '경첩 판재 등급 hinge_fixed 값 안', 63: '경첩 형강 hinge_fixed·hinge_door CAD', 71: '평면 유리 door_lens 값',
       73: '칸막이·물받이 덮개 CAD, 공급사 조립·붙임 0.2 만'}

def main():
    stamp = {f: time.strftime('%m-%d %H:%M UTC', time.gmtime(os.path.getmtime(os.path.join(HP10, f)))) for f in ('parts.json', 'fasteners.json')}
    for k, v in PRICE.items(): c.COTS[k] = v
    for k, v in ZERO.items(): c.COTS[k] = (0.0, v)
    for k in NUTS: c.COTS[k] = (0.0, '조건부 너트·탭 1.3 / 살창')
    c.COTS['ntc_fire'] = (0.65, c.COTS['ntc_fire'][1]) if 'ntc_fire' in c.COTS else (0.65, '')
    parts = c.parts
    # 'other' 로 빠지는 custom 도 PRICE/ZERO 를 보도록
    orig_classify = c.classify
    def classify(name, v):
        if name in ZERO or any(name.startswith(p) for p in NUTS): return 'cots'
        if name in PRICE and v['kind'] == 'custom' and orig_classify(name, v) == 'other': return 'cots'
        return orig_classify(name, v)
    c.classify = classify
    k = c.run(c.KOREA); o = c.run(None)

    sys.path.insert(0, os.path.join(H, '..'))
    HP = ('compressor_R290', 'evaporator', 'condenser', 'aux_condenser', 'pipe_', 'capillary_tube', 'filter_drier', 'hp_switch',
          'service_port', 'ntc_discharge', 'ntc_cond_out', 'ntc_evap_in', 'ntc_suction', 'cmp_grommet', 'cmp_sleeve', 'cmp_terminal_cover',
          'aux_bracket', 'run_capacitor', 'hp_pallet', 'lp_switch', 'comp_', 'dis_pclip', 'evap_in_stub', 'aux_pclip')
    is_hp = lambda n: any(n.startswith(x) for x in HP)
    ko = {r['name']: r for r in k['rows']}; ov = {r['name']: r for r in o['rows']}
    hp_sup = sum(ov[n]['unit'] for n in ko if is_hp(n)) + ov['R290 140 g + 충전·헬륨 리크·성능 시험']['unit']
    module_price = hp_sup * 1.09 + 2.5
    labor = 53.59 / 60 * 28.0
    direct = module_price + labor + sum(r['unit'] for n, r in ko.items() if not (is_hp(n) or n.startswith('R290 140 g') or n.startswith('조립·시험 인건비')))
    mc = json.load(open(os.path.join(H, '..', 'out', 'module_cost.json')))
    ex = list(mc['extras'].items())
    ex_keep = sum((DROP[i] if i in DROP else v) for i, (kk, v) in enumerate(ex))
    ex_drop = sum(v - DROP[i] for i, (kk, v) in enumerate(ex) if i in DROP)
    ADJ = {'knob': -1.75, 'button_start': -1.95, 'door_ring': -0.5, 'control_skin': 0.2, 'band_control_homelip': 0.2, 'band_drawer': 0.15}
    HAND = {'door_bowl': 1.70, 'door_trim': 0.49, 'control_skin': 1.05, 'band_control_homelip': 1.38, 'band_drawer': 0.71, 'knob': -1.12 + 1.75 - 1.75, 'button_start': -1.31, 'button_power': -0.04, 'button_opt_1': -0.04, 'button_opt_2': -0.04, 'button_opt_3': -0.04, 'kick_flap': 1.02, 'drum_motor': 0.90, 'fan_motor_inner_100W (인증 250절 01-01 16:24 확정: 축 100 W 상한 + 100 W 급)': -1.25, 'dup_ui_carrier_fr_extras (인증 251절: CAD 0.47 과 extras 0.42 두 번)': -0.42, 'dup_lint_reed_in_R290_extras (인증 251절: 홀 센서로 바뀐 뒤 남은 린트 리드 몫)': -0.10, 'controller_pcb_no_wifi (사용자 01-01 16:00 와이파이 빼기, 전장 −1.3~−1.8, 구성 나오면 고침)': -1.55, 'defl_pulley_bracket': 0.15, 'drum_belt': 0.20, 'motor_swing_plate': 0.40, 'aux_fan_120': 0.10, '조립·시험 인건비 (70 분, 사람 그대로 R4: 29.99 에 맞춤)': -2.70, 'motor_swing_wire_guard': -0.42, 'cap_hat': -0.49, 'cap_clip_post': -0.52, 'cap_clip_bar': -0.04, 'capillary_cap': -0.05, 'hp_pallet_capillary_move': 0.0, 'base_row_weldnut_8': 0.55, 'bearing_cup_weld_sizing_plating (11판: 점용접 18 + 사이징 + 모자 두 번 드로잉 + 아연 니켈 둘, 모델에 없음; 7+8 순을 생산기술 −2.5 에 맞춤)': 2.92}  # d2_10kg_hand.md 손 계산과 모델의 차 (ADJ 뒤)
    for kk, vv in HAND.items(): ADJ[kk] = ADJ.get(kk, 0) + vv  # 모델의 '도장' 2.1 은 큰 문 외판 값 → 작은 부품은 면적대로; '뒤 인쇄' 는 재료 글에 있어 빠졌던 것
    direct += sum(ADJ.values())
    total = (direct + ex_keep) * 1.12 - 6.05
    # 비교용 옛 값 (hp2)
    sys.path.insert(0, os.path.join(H, '..')); cm2 = importlib.import_module('cost_model')
    def mod_groups(rows):
        g = {}
        for r in rows: g[r.get('module', '-')] = g.get(r.get('module', '-'), 0) + r['unit']
        return g
    k2 = cm2.run(cm2.KOREA)
    out = dict(parts_stamp=stamp, n_parts=len(parts), n_fast=len(c.fast), module_price=round(module_price, 2), labor=round(labor, 2),
               direct_parts=round(direct, 2), adj=round(sum(ADJ.values()), 2), extras_keep=round(ex_keep, 2), extras_dropped=round(ex_drop, 2), total=round(total, 2),
               old_total=mc['total'], diff=round(total - mc['total'], 2),
               by_module_new={m: round(v, 2) for m, v in sorted(mod_groups(k['rows']).items())},
               by_module_old={m: round(v, 2) for m, v in sorted(mod_groups(k2['rows']).items())})
    os.makedirs(os.path.join(H, 'out10'), exist_ok=True)
    json.dump(out, open(os.path.join(H, 'out10', 'recalc.json'), 'w'), indent=1, ensure_ascii=False)
    old = {r['name']: r['unit'] for r in k2['rows']}
    with open(os.path.join(H, 'out10', 'rows.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['name', 'module', 'cls', 'unit_new', 'unit_old_hp2', 'note'])
        for r in k['rows']: w.writerow([r['name'], r.get('module'), r['cls'], round(r['unit'], 3), round(old.get(r['name'], 0), 3) if r['name'] in old else '', r['note'][:80]])
        for n in old:
            if n not in ko: w.writerow([n, '', 'gone', 0, round(old[n], 3), 'hp2 에만 있음'])
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out, k, k2
if __name__ == '__main__': main()
