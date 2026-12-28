"""밀봉 히트펌프 모듈 공급사 납품안 원가 (한국 생산, 2026-12-22).
설계 dfa_module.json: 라인 조립 36.5 분, 나사 140개, 모듈-본체 냉매 이음 0, 받침판 hp_pallet SPCC 2.0.
가정: 모듈 공급사는 중국/태국급 가공 단가(배수 1.0), 공급사 공임·마진 9 %, 충전 모듈 운송·포장 2.5 $.
"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import cost_model as c
HP = ('compressor_R290', 'evaporator', 'condenser', 'aux_condenser', 'pipe_', 'capillary_tube', 'filter_drier', 'hp_switch',
      'service_port', 'ntc_discharge', 'ntc_cond_out', 'ntc_evap_in', 'ntc_suction', 'cmp_grommet', 'cmp_sleeve', 'cmp_terminal_cover',
      'aux_bracket', 'run_capacitor', 'hp_pallet')
def is_hp(n): return any(n.startswith(k) for k in HP)

def module_case(S=c.KOREA, asm_min=36.5, n_fast=140, margin=0.09, freight=2.5, labor_extra_min=0.0, extra=0.0):
    k = c.run(S); o = c.run(None)   # 한국 / 해외 단가 (해외 = 공급사 단가)
    ko = {r['name']: r for r in k['rows']}; ov = {r['name']: r for r in o['rows']}
    hp_names = [n for n in ko if is_hp(n)]
    hp_supplier = sum(ov[n]['unit'] for n in hp_names) + ov['R290 140 g + 충전·헬륨 리크·성능 시험']['unit']
    module_price = hp_supplier * (1 + margin) + freight
    # 받침판 (SPCC 2.0 약 400x550, 등뼈 1.5, 클린치 너트) - 공급사 제작, 금형은 우리 소유 (한국 기준 금형으로 계산)
    pallet = 0.0; pallet_tool = 0.0   # hp_pallet 은 parts.json 에 들어 있어 HP 목록으로 공급사 단가 처리
    direct = 0.0
    for n, r in ko.items():
        if is_hp(n) or n.startswith('R290 140 g'): continue
        if n.startswith('조립·시험 인건비'): continue
        direct += r['unit']
    N = S.get('volume_yr', 30000) * 5 if 'volume_yr' in S else c.BASE['volume_yr'] * c.BASE['years']
    labor = (asm_min + labor_extra_min) / 60 * S['labor_h']
    direct += module_price + pallet + pallet_tool / N + labor + extra
    total = direct * (1 + S['overhead'])
    return dict(module_price=module_price, hp_supplier=hp_supplier, pallet=pallet, labor=labor, direct=direct, total=total,
                base_total=k['total'], tool_total=k['tool_total'] + pallet_tool)

if __name__ == '__main__':
    m = module_case()
    print({a: round(b, 2) for a, b in m.items()})
    json.dump(m, open(os.path.join(H, 'out', 'module_cost.json'), 'w'), indent=1)
