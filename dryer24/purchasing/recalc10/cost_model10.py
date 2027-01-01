"""구매 부서 원가 모델 (should-cost) - 24인치 히트펌프 건조기 hp2.

입력: ../hp2/out/parts.json, fasteners.json, dfm.json, mold.json
출력: out/cost.json, out/bom_cost.csv
가정 시나리오: 연 30,000대 x 5년 (금형 상각 150,000대), 생산지 중국/태국급 인건비.
모든 단가는 USD, 2026-12 시세 + 가정. PRICE_SRC 에 근거를 적어 둠.
"""
import json, math, csv, os, re, sys, copy
H = os.path.dirname(os.path.abspath(__file__))
P = os.environ.get('CM_PARTS', os.path.join(H, '..', '..', 'hp10', 'out'))
OUT = os.path.join(H, 'out10'); os.makedirs(OUT, exist_ok=True)
parts = json.load(open(os.path.join(P, 'parts.json')))
fast = json.load(open(os.path.join(P, 'fasteners.json')))
dfm = json.load(open(os.path.join(P, 'dfm.json')))
mold = json.load(open(os.path.join(P, 'mold.json')))

BASE = dict(volume_yr=30000, years=5, labor_h=7.0, fx=1340.0, scrap=0.03, logistics=0.04, overhead=0.10, proc_mult=1.0, tool_mult=1.0)
# 한국 생산 (2026-12-22 사용자: 생산은 한국): 인건비 28 $/h (연 약 7,000만 원 부담), 가공·도장 단가 1.6배, 금형 1.6배, 간접비 12 %
KOREA = dict(labor_h=28.0, proc_mult=1.6, tool_mult=1.6, overhead=0.12)

# ---- 재료 단가 USD/kg (공장 도착, 슬리팅·컴파운딩 포함) ----
MAT = {  # key: (밀도 g/cm3, USD/kg, 근거)
 'SECC':   (7.85, 0.85, 'HDG SGCC 1.0 FOB 중국 568 $/t (Mysteel 12-18) + 전기아연·슬리팅·운송'),
 'SPCC':   (7.85, 0.72, 'HDG 시세에서 도금분 뺀 냉연 추정'),
 'PCM':    (7.85, 1.12, '가전용 선도장 강판 GI Z12 이상 기재 (QA 조건), 도금강판 + 0.3 $/kg 안팎 (가정)'),
 'STS430': (7.70, 1.55, '중국산 스테인리스 코일 FOB 2,400~2,500 $/t (304 기준, SteelOrbis 2026-04), 430 은 니켈 없어 약 35 % 낮게 잡음'),
 'S45C':   (7.85, 1.0, '봉강 추정'),
 'ADC12':  (2.74, 2.9, 'LME Al 2,925 $/t (12-18) + 2차 합금 프리미엄'),
 'Cu':     (8.94, 14.5, 'LME Cu 11,866 $/t (12-18) + 내면홈관 가공비 약 2.6 $/kg'),
 'Al_fin': (2.70, 4.4, 'LME Al 2,925 $/t + 친수 코팅 핀 스톡 가공비'),
 'PP':     (0.905, 1.05, '아시아 PP 호모 (가정, 범위 0.9~1.2)'),
 'PP-T20': (1.05, 1.25, 'PP + 탤크 컴파운딩 (영국 PP-TF 0.76 $/kg 2025-01 은 범용 등급, 가전 사양은 높게 잡음)'),
 'PP-G20': (1.04, 1.65, '유리섬유 컴파운드 (가정)'),
 'ABS':    (1.05, 1.55, '아시아 ABS 약세장 (ChemOrbis 2026 하락 기사), 가정'),
 'PC':     (1.20, 2.40, '투명 PC 사출 등급 (가정)'),
 'PMMA':   (1.19, 2.20, '가정'),
 'PA66':   (1.14, 3.00, '가정'),
 'PBT':    (1.31, 2.80, '가정'),
 'EPDM':   (1.20, 3.0, '압출 프로파일 가정'),
}
def mat_key(m):
    m2 = m.upper()
    for k, pat in [('PCM','PCM'),('STS430','STS430'),('SECC','SECC'),('SPCC','SPCC'),('S45C','S45C'),('ADC12','ADC12'),
                   ('PP-T20','PP-T20'),('PP-G20','PP-G20'),('PC','PC '),('PMMA','PMMA'),('PA66','PA66'),('ABS','ABS'),('PBT','PBT')]:
        if pat in m2 + ' ': return k
    if m2.startswith('PC'): return 'PC'
    if m2.startswith('PP'): return 'PP'
    return None

# ---- 표준품(구매품) 단가 USD/개, 연 3만 대 기준 견적 수준 가정 ----
COTS = {
 'compressor_R290': (60.0, '건조기용 R290 BLDC 인버터 로터리 약 7 cc, 35~90 Hz (2026-12-23 사용자 인버터 1종 확정, 정속 8 cc 42 $ + 18). 가정'),
 'drum_motor': (16.5, 'BLDC 75 W + 드라이버(주 PCB) - 2026-12-20 성능 부서 채택, 유도전동기 13.5 $ + 정역 릴레이 대비 +3 $'),
 'fan_motor_extrotor': (14.0, '외장 로터 BLDC 120 W (드라이버는 주 PCB)'),
 'aux_fan_120': (1.6, 'DC 12 V 120x25 축류팬'),
 'condensate_pump': (5.5, '15 W 응축수 펌프 + 플로트'),
 'filter_drier': (0.9, ''), 'hp_switch': (3.2, '26 bar 수동 복귀'), 'service_port': (0.7, 'R290 전용 슈레더'),
 'door_switch': (0.45, ''), 'emi_filter': (3.1, '인버터 고조파·EMC 대책 보강 +0.9'), 'run_capacitor': (1.3, '8 cc 압축기용 (한 단계 작음)'),
 'harness_ui': (2.2, ''), 'harness_drive': (5.0, ''), 'power_cord': (2.0, '3x1.5 1.8 m 인증품'),
 'bearing_6204': (0.75, ''), 'idler_pulley': (1.1, ''), 'drum_roller': (0.85, ''), 'drum_belt': (1.5, '4PJ 2075'),
 'idler_torsion_spring': (0.12, ''), 'circlip': (0.04, ''), 'leveling_foot': (0.30, ''), 'weldnut': (0.03, ''),
 'cmp_grommet': (0.12, ''), 'cmp_sleeve': (0.05, ''), 'pipe_grommet': (0.04, ''), 'cmp_terminal_cover': (0.0, '압축기에 포함 (단자 덮개만, PBT V-0 GW 성적서; PTC 기동기·OLP 없음 — 인버터, 12-26 전장)'),
 'ntc': (0.32, ''), 'ntc_fire': (0.65, '화재 전용 NTC 10 kΩ 1 %, B ±0.75 %, 최고 125 °C 이상 유리 봉지 + 금속 탐침 (12-26 전장 사양, 일반 0.32 대비 +0.33)'), 'ntc_grommet': (0.03, ''), 'pcb_standoffs': (0.16, '4개'), 'rear_duct_foam': (0.80, '난연 XPE (HF-1) 5 mm 약 0.083 m² x 2.0 $/m² + 3 mm 약 0.19 m² x 1.4 $/m² = 0.43 x 스크랩 1.15 x 난연 1.3 = 0.65 + 덕트 공급사 선부착 2조각 0.15 (12-24 16:0x, 부피 986 cm³)'), 'ipm_heatsink': (2.3, 'Al 방열판 100x60x28 핀 24장 1.0 t (12-24): 핀 간격 4.2 mm·높이비 27 이라 압출 한계, 스카이빙 가정 + 열 패드'), 'ipm_fan': (1.75, 'DC 24 V 40 mm 볼 베어링 PWM 4선 팬 + 커넥터 (12-24)'), 'dis_pclip': (0.09, 'EPDM 라이닝 P 클립 (나사는 체결 부품에 포함)'), 'pcb_components': (0.0, '주 PCB 값에 포함'),
 'rb_standoff': (0.12, ''), 'roller_spacer': (0.06, ''), 'hinge_pin': (0.22, 'STS304 헤딩'),
 'drum_motor_pulley': (0.30, ''), 'hose_fill': (0.55, ''), 'hose_overflow': (0.05, ''), 'plinth_sponge': (0.45, ''),
 'evap_side_foam': (0.05, ''), 'evap_top_foam': (0.25, ''), 'cond_top_foam': (0.40, '내열 등급'), 'plinth_cassette_seal': (0.12, ''),
}
def cots_price(n):
    for k in sorted(COTS, key=len, reverse=True):
        if n == k or re.fullmatch(re.escape(k) + r'(_\d+)?', n): return COTS[k]
    for k in sorted(COTS, key=len, reverse=True):
        if n.startswith(k): return COTS[k]
    for k, v in COTS.items():
        if k in n: return v
    return None

# ---- 특수 제작품 (직접 원가 계산) ----
def hx_cost(tubes, d, t, L, fins, fin_area_mm2, fin_t=0.11, bends=0):
    cu_m = tubes * L + bends * 0.035
    cu_kg = math.pi * (d - t) * t * 1e-6 * 8940 * cu_m
    al_kg = fins * fin_t * fin_area_mm2 * 1e-9 * 2700 * 0.92
    mat = cu_kg * MAT['Cu'][1] * 1.04 + al_kg * MAT['Al_fin'][1] * 1.08
    proc = 1.5 + 0.004 * fins + 0.06 * bends   # 핀 프레스·확관·U벤드 경납·리크 시험
    return mat, proc, dict(cu_kg=round(cu_kg, 3), al_kg=round(al_kg, 3))

SPECIAL = {}
EVAP_ROWS = int(os.environ.get('EVAP_ROWS', '3'))
if EVAP_ROWS == 4:
    m, p, x = hx_cost(32, 7.0, 0.25, 0.292, 100, 190 * 92, bends=31); SPECIAL['evaporator'] = (m, p + 0.07, '증발기 4열 (안 B, 하우징 금형 수정 상각 포함) ' + str(x))
else:
    m, p, x = hx_cost(24, 7.0, 0.25, 0.292, 100, 190 * 69, bends=23); SPECIAL['evaporator'] = (m, p, '증발기 3열 ' + str(x))
m, p, x = hx_cost(28, 5.0, 0.20, 0.292, 141, 190 * 78, bends=27); SPECIAL['condenser'] = (m, p, '응축기 ' + str(x))
m, p, x = hx_cost(16, 7.0, 0.25, 0.132, 105, 217 * 37, fin_t=0.11, bends=15); SPECIAL['aux_condenser'] = (m, p, '보조 응축기 ' + str(x))
SPECIAL['main_pcb'] = (27.05, 1.8, '2026-12-24 전장 칩 설계 반영: 반도체 20.4 (RL78 #BA0 1.3) (구매 목표가, out/chip_bom_purchasing.csv) + 수동·자기·커넥터 약 9.1 - PFC 2.5 (extras 에 따로) = 27.05. 이전: 정역 릴레이, 드럼 BLDC 드라이버(IPM), 압축기 IPM 구동(+6, 전류 검출·DC 링크), 압축기 릴레이 삭제(-0.5), 전원부 - 부품 17.0 + SMT/THT 1.8 (가정, 2026-12-23 인버터)')
SPECIAL['controller_pcb'] = (5.8, 0.9, 'ESP32-S3 모듈 2.2 (화면·Wi-Fi 전용, 건조 제어는 주 PCB RL78/G23 - 12-24) + 표시부 + 엔코더 (가정)')
SPECIAL['capillary_tube'] = (0.15, 0.15, '')
SPECIAL['moisture_bars'] = (0.05, 0.25, '')
SPECIAL['rear_felt_seal'] = (2.6 + 0.17, 0.35, '표준 아라미드 펠트 약 0.10 m2 x 26 $/m2 (가정) + 예압 3 mm EPDM 폼 받침 0.17 $ (QA 영구변형 크면 웨이브 링 +0.4) + 접착')
SPECIAL['front_felt_seal'] = (3.4 + 0.23, 0.35, '표준 아라미드 펠트 약 0.13 m2 x 26 $/m2 (가정) + 예압 3 mm EPDM 폼 받침 0.23 $ (QA 영구변형 크면 웨이브 링 +0.4) + 접착')
SPECIAL['module_seal_gasket'] = (0.45, 0.25, 'EPDM 속 빈 D 압출 약 1.7 m')
SPECIAL['door_gasket'] = (0.9, 0.3, '실리콘 벌브 약 1.3 m')
SPECIAL['fan_inlet_gasket'] = (0.05, 0.02, '')
SPECIAL['drum_hub'] = (0.3, 1.6, 'S45C 선반 + 스냅링 홈')
SPECIAL['water_tank'] = (1365.83 * 0.4 * 0.905 / 1000 * 1.1 * 1.05 + 0.15, 0.9, '블로우 성형 (벽 부피 추정 40 %) + 손잡이 사출 + 자석 플로트')
SPECIAL['lint_filter'] = (0.35, 0.55, 'PP 인서트 사출 + STS304 #80 망 2겹')

# ---- 판금 ----
def sheet_cost(name, v, t, blank, n_holes, n_cut, mkey, painted, method):
    area = blank[0] * blank[1] * 1e-6
    kg = area * t * 1e-3 * 7850 if mkey != 'STS430' else area * t * 1e-3 * 7700
    mat = kg * MAT[mkey][1] * (1 + 0.06)  # 네스팅 손실 6 %
    cut_len = 2 * (blank[0] + blank[1]) + n_holes * math.pi * 6 + n_cut * 250
    bends = 4 if min(blank) > 300 else 2
    if method == 'laser':
        t_cut = cut_len / (12000 / 60 if t <= 1.0 else 7000 / 60) + (n_holes + n_cut) * 0.6
        proc = t_cut / 3600 * 55 + bends * 12 / 3600 * 32 + 0.05
        tool = 0
    else:   # 순차/트랜스퍼 금형
        hits = 1 + math.ceil(n_holes / 12) + n_cut + bends
        proc = hits * 0.035 + 0.06
        tool = 6000 + 1.0e4 * area + 700 * (n_cut + bends) + 25 * n_holes
    paint = 0
    if painted:
        paint = area * 1.15 * 3.2   # 분체도장 한 면+모서리, 3.2 $/m2 (중국 라인 가정)
    return mat, proc, paint, tool, kg

def guess_sheet(v, t):
    # dfm 에 없는 판금: 부피/두께로 판 면적, 정사각 근사
    area_mm2 = v['volume_cm3'] * 1000 / t
    s = math.sqrt(area_mm2) * 1.08
    return [s, s]

# ---- 사출 ----
def inj_cost(name, v, mkey, cav=1, family=1):
    dm = dfm['molded'].get(name, {})
    mm = mold.get(name, {})
    dens, price = MAT[mkey][0], MAT[mkey][1]
    vol = v['volume_cm3'] / max(1, (3 if name == 'drum_lifters_x3' else 1))
    nper = 3 if name == 'drum_lifters_x3' else 1
    kg = vol * dens / 1000
    mat = kg * price * 1.04 * nper   # 런너·스크랩 4 %
    proj = dm.get('projected_cm2', None)
    bb = sorted(v['bbox'])
    proj_bb = bb[1] * bb[2] / 100 * 0.6
    proj = max(proj or 0, proj_bb) if name not in ('drum_lifters_x3',) else max(proj or 0, 484 * 40 / 100)
    clamp = max(50, proj * 0.40 * cav)   # 0.4 t/cm2
    rate = 14 + 0.035 * clamp
    t_cool = mm.get('cooling_nom_s') or 8.0
    t_fill = mm.get('t_fill_s') or 1.0
    depth = mm.get('depth_mm') or 20
    cyc = t_fill + t_cool + 3.0 + 0.02 * depth + (4 if mkey in ('PC', 'PMMA') else 0) + (3 if dm.get('undercut_area_cm2', 0) > 30 else 0)
    proc = rate * cyc / 3600 / cav / 0.85 * nper / (nper if name == 'drum_lifters_x3' else 1)
    # 금형: 중국 P20/718 급 + 슬라이드
    under = dm.get('undercut_area_cm2', 0)
    sliders = 0 if under < 5 else (1 if under < 30 else (2 if under < 120 else 4))
    tool = (7000 + 22 * proj + 3500 * sliders) * (1 + 0.25 * (cav - 1)) * (1.35 if mkey in ('PC', 'ABS', 'PMMA') else 1.0)
    return mat, proc, tool, kg * nper, dict(clamp_t=round(clamp), cycle_s=round(cyc, 1), sliders=sliders, cav=cav)

def classify(name, v):
    mt, pr = v['material'], v['process']
    if v['kind'] == 'cots': return 'cots'
    if name in SPECIAL: return 'special'
    if '사출' in pr and '블로우' not in pr: return 'inject'
    if '다이캐스트' in pr: return 'diecast'
    if '강판' in mt or 'STS430' in mt or '스테인리스' in mt: return 'sheet'
    if '사출' in pr: return 'inject'
    if mt.startswith('Cu'): return 'pipe'
    return 'other'

def run(S=None, opts=None):
    S = dict(BASE, **(S or {})); opts = opts or {}
    N = S['volume_yr'] * S['years']
    rows = []
    for name, v in parts.items():
        c = classify(name, v)
        mat = proc = paint = tool = 0.0; kg = None; note = ''; src = ''
        if c == 'cots':
            pv = cots_price(name)
            if pv is None: pv = (0.5, '미분류 표준품 0.5 $ 가정'); 
            mat, note = pv; src = 'COTS'
        elif c == 'special':
            mat, proc, note = SPECIAL[name]
            if name.endswith('felt_seal') and opts.get('pet_felt'):
                pre = 0.17 if 'rear' in name else 0.23; mat = (mat - pre) * 0.18 + pre; note += ' -> PET 니들 펠트 (안 1)'
        elif c == 'sheet':
            _m = re.findall(r'(\d+\.\d+|\d+)', v['material'].split('(')[0]); t = float(_m[-1]) if _m else 1.0
            sm = dfm['sheet_metal'].get(name)
            blank = sm['blank_mm'] if sm else guess_sheet(v, t)
            nh = sm['holes'] if sm else 4; ncut = sm['cutouts'] if sm else 0
            mkey = 'STS430' if 'STS430' in v['material'] else ('SECC' if 'SECC' in v['material'] else 'SPCC')
            painted = '도장' in v['process'] and '분체' in v['process']
            if painted and opts.get('pcm') and name in ('side_panel_L', 'side_panel_R', 'top_panel'):
                mkey = 'PCM'; painted = False; note = 'PCM 선도장 GI Z12+/GL AZ150 (안 2, QA 조건: T-bend 1T, 안쪽 R 1.0t, 보이는 모서리 펀칭)'
            if painted and opts.get('rear_bare') and name == 'rear_panel':
                painted = False; note = '뒤판 무도장 (안 2)'
            big = blank[0] * blank[1] > 0.15e6
            method = opts.get('sheet_method', 'auto')
            if method == 'auto':
                ml = sheet_cost(name, v, t, blank, nh, ncut, mkey, painted, 'laser')
                mp = sheet_cost(name, v, t, blank, nh, ncut, mkey, painted, 'press')
                tot_l = ml[1]; tot_p = mp[1] + mp[3] / N
                method_used = 'press' if tot_p < tot_l else 'laser'
            else: method_used = method
            if opts.get('laser_small') and blank[0] * blank[1] < 0.06e6 and '프레스' not in v['process']: method_used = 'laser'
            if '프레스' in v['process'] and '레이저' not in v['process']: method_used = 'press'
            mat, proc, paint, tool, kg = sheet_cost(name, v, t, blank, nh, ncut, mkey, painted, method_used)
            if name == 'drum_shell': proc += 2.5; note += ' 엠보·롤·심용접'
            if name == 'drum_rear_head': proc += 0.6; note += ' Ø6 x 704 천공(멀티 펀치)'
            if '스폿' in v['process']: proc += 0.02 * 10
            if '도금' in v['material']: paint += kg * (0.9 if 'Zn-Ni' in v['material'] or '아연 니켈' in v['material'] else 0.3)
            if '웰드너트' in v['process'] or '클린치' in v['process']: proc += 0.15
            src = method_used
        elif c == 'inject':
            mk = mat_key(v['material']) or 'PP'
            if name == 'drum_lifters_x3': mk = 'PP'
            cav = {'button_cap_1': 4, 'knob': 2, 'door_catch': 2, 'display_lens': 2}.get(name, 1)
            if re.match(r'button_cap_[234]', name): continue_flag = True
            mat, proc, tool, kg, info = inj_cost(name, v, mk, cav=cav)
            note = f"{mk} {info}"
            if name == 'rear_duct': proc += 0.35; tool = tool * 1.25 + 15000; note += ' + 2분할 + 진동용착 지그'
            if '도장' in v['material'] or '도장' in v['process']:
                if opts.get('moldin_door') and name == 'door_outer': note += ' -> 원착 고광택 (안 4)'; tool += 6000
                else: paint += 2.1
            if '크롬' in v['material']:
                if opts.get('knob_paint'): paint += 0.12; note += ' -> 메탈릭 도장 (안 5)'
                else: paint += 0.45
            if '인쇄' in v['process']: paint += 0.15
            if '하드코팅' in v['process']: paint += 0.12
            if re.match(r'button_cap_[234]', name): tool = 0
            src = 'inject'
        elif c == 'diecast':
            kg = v['volume_cm3'] * 2.74 / 1000
            mat = kg * MAT['ADC12'][1] * 1.08; proc = 1.4 + 1.2; tool = 28000; note = '다이캐스트 + H7 보링'; src = 'diecast'
        elif c == 'pipe':
            kg = v['volume_cm3'] * 8.94 / 1000; mat = kg * MAT['Cu'][1]; proc = 0.45; note = '절단·벤딩·경납'; src = 'pipe'
        else:
            pv = cots_price(name)
            if pv is not None: mat, note = pv; src = 'COTS'
            else: mat = 0.5; note = '미분류'; src = 'other'
        rows.append(dict(name=name, module=v['module'], cls=c, material=v['material'], kg=None if kg is None else round(kg, 3),
                         mat=mat, proc=proc, finish=paint, tool=tool, tool_per_unit=tool / N, note=note, how=src))
    # 체결 부품
    fast_cost = 0; nwasher = 0
    for f in fast:
        d = f['d']; s = f['spec']
        base = 0.006 + 0.003 * d if 'ST' in s or 'PT' in s else 0.008 + 0.004 * d
        if 'M8x63' in s or 'M8x33' in s or '어깨' in s: base = 0.12
        if '와셔' in s:
            nwasher += 1
            base += 0.0 if opts.get('flange_screw') else 0.012
            if opts.get('flange_screw'): base += 0.008   # 플랜지 머리 태핑 단가 상승분
        fast_cost += base
    rows.append(dict(name=f'체결 부품 {len(fast)}개', module='-', cls='fastener', material='', kg=None, mat=fast_cost, proc=0, finish=0, tool=0, tool_per_unit=0,
                     note=f'와셔 {nwasher}개 포함', how='COTS'))
    # R290 + 충전·시험
    rows.append(dict(name='R290 140 g + 충전·헬륨 리크·성능 시험', module='M3', cls='process', material='R290', kg=0.14, mat=0.14 * 6.0,
                     proc=2.6, finish=0, tool=0, tool_per_unit=0, note='', how=''))
    # 포장·인쇄물
    rows.append(dict(name='포장 (골판지 5겹 + EPS 완충 + PE 백)', module='PKG', cls='pack', material='', kg=None,
                     mat=5.2 if not opts.get('pulp_pack') else 5.0, proc=0, finish=0, tool=4000, tool_per_unit=4000 / N, note='', how=''))
    rows.append(dict(name='인쇄물 (설명서·에너지 라벨·정격 라벨·경고 라벨)', module='PKG', cls='print', material='', kg=None,
                     mat=0.9 if not opts.get('qr_manual') else 0.35, proc=0, finish=0, tool=0, tool_per_unit=0, note='', how=''))
    # 조립 인건비
    n_parts = len(parts); n_fast = len(fast)
    t_asm = n_parts * 7 + n_fast * 6 + (nwasher * 2 if not opts.get('flange_screw') else 0) + 10 * 35 + 6 * 60 + 240
    labor = t_asm / 3600 * S['labor_h']
    rows.append(dict(name=f'조립·시험 인건비 ({t_asm/60:.0f} 분)', module='ASM', cls='labor', material='', kg=None, mat=0, proc=labor,
                     finish=0, tool=0, tool_per_unit=0, note=f'부품 {n_parts}x7 s + 나사 {n_fast}x6 s + 와셔 2 s + 경납 10x35 s + 시험 6 분 + 기타 4 분', how=''))
    for r in rows:
        if r['cls'] not in ('cots', 'fastener', 'labor', 'pack', 'print'):
            r['proc'] *= S['proc_mult']; r['finish'] *= S['proc_mult']
        r['tool'] *= S['tool_mult']; r['tool_per_unit'] = r['tool'] / N
        bought = r['mat'] if r['cls'] in ('cots', 'fastener') else 0
        r['unit'] = (r['mat'] + r['proc'] + r['finish']) * (1 + (S['scrap'] if r['cls'] not in ('labor',) else 0)) + bought * S['logistics'] + r['tool_per_unit']
    direct = sum(r['unit'] for r in rows)
    total = direct * (1 + S['overhead'])
    tool_total = sum(r['tool'] for r in rows)
    return dict(S=S, opts=opts, rows=rows, direct=direct, total=total, tool_total=tool_total, nwasher=nwasher, t_asm_min=t_asm / 60)

SCEN = [
 ('A1', '드럼 펠트 실: 아라미드 -> PET 니들 펠트', dict(pet_felt=1), 'QA', '드럼 입구 57 C, 펠트 자리 60~65 C 라 PET (연속 120 C 급) 로 충분. 마모 시험 1,000 h 필요'),
 ('A2', '옆판·윗판 분체도장 -> PCM 선도장 강판, 뒤판 무도장 (앞판은 후도장 유지)', dict(pcm=1, rear_bare=1), 'QA', '도장 라인이 없어짐. 절곡 R 의 도막 균열·모서리 녹 기준을 QA 가 정해야 함'),
 ('A3', '나사 + 평와셔 36조 -> 플랜지 머리 나사', dict(flange_screw=1), '설계', '여유 구멍 지름에 맞춰 플랜지 Ø10 / Ø13 두 가지로 통일'),
 ('A4', '문 외판 ABS 도장 -> 원착 고광택 ABS', dict(moldin_door=1), 'QA', '게이트 3점이라 웰드라인이 보일 수 있음. 히트 앤 쿨 금형 또는 게이트 재배치 필요'),
 ('A5', '노브 크롬 도금 -> 메탈릭 도장', dict(knob_paint=1), 'QA', '촉감·내마모 기준'),
 ('A6', '종이 설명서 -> 요약 1장 + QR', dict(qr_manual=1), '법규', '안전 경고는 종이로 남김 (R290 가연성 경고 필수)'),
]

def scenarios(S=None):
    base = run(S)
    out = []
    allopt = {}
    for k, title, o, owner, why in SCEN:
        r = run(S, o); allopt.update(o)
        out.append(dict(id=k, title=title, owner=owner, why=why, save=base['total'] - r['total'],
                        tool_delta=r['tool_total'] - base['tool_total']))
    r_all = run(S, allopt)
    return base, out, r_all

if __name__ == '__main__':
    R = run()
    rows = sorted(R['rows'], key=lambda r: -r['unit'])
    for r in rows[:40]: print(f"{r['name'][:34]:34s} {r['cls']:8s} {r['unit']:7.2f}  tool {r['tool']:8.0f}  {r['how']} {r['note'][:60]}")
    print('direct', round(R['direct'], 2), 'total', round(R['total'], 2), 'tooling', round(R['tool_total']))
